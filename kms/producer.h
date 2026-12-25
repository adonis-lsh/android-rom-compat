// ARM64 Pie lab: two processes, two shared buffers, explicit sync_file fences.
#include "lab.h"
#include "gralloc.h"
#ifdef HWC_SCENE
#include "scene.h"
#endif
typedef struct { void *ptr; L len; } Vec;
typedef struct { void *name; U len; Vec *vec; L n; void *ctrl; L size; int flags; } Msg;
typedef struct { L size; int level,type,file,pad; } Rights;
typedef struct { U number,pitch; } Packet;
typedef struct { int fd; short events,revents; } Poll;
extern int socketpair(int,int,int,int*),fork(void),getpid(void),waitpid(int,int*,int);
extern int close(int),sync_wait(int,int),poll(Poll*,U,int),strcmp(const char*,const char*);
extern long sendmsg(int,Msg*,int),recvmsg(int,Msg*,int);
extern int drmPrimeHandleToFD(int,U,U,int*),drmPrimeFDToHandle(int,int,U*);
extern int ioctl(int,L,...),drmSetClientCap(int,L,L);
static int sock;
static U pitch;
static void sendfd(U id,int file){
 Packet p={id,pitch};
 Vec v={&p,sizeof p};
 Rights rights={20,1,1,file,0};
 Msg msg={0,0,&v,1,&rights,file<0?0:sizeof rights,0};
 CHECK(sendmsg(sock,&msg,0)==sizeof p);
}
static int receive(U id,int want){
 Packet p={0};
 Vec v={&p,sizeof p};
 Rights rights={0};
 Msg msg={0,0,&v,1,&rights,sizeof rights,0};
 Poll q={sock,1,0};
 CHECK(poll(&q,1,12000)==1 && (q.revents&1));
 CHECK(recvmsg(sock,&msg,0)==sizeof p && !(msg.flags&0x28) && p.number==id);
 pitch=p.pitch;
 if(!want){CHECK(!msg.size);return -1;}
 CHECK(msg.size==24 && rights.size==20 && rights.level==1 && rights.type==1 && rights.file>=0);
 return rights.file;
}
typedef struct {char name[32];int status;U flags,count,pad;L details;} SyncInfo;
extern SyncInfo *sync_file_info(int);
extern void sync_file_info_free(SyncInfo*);
static void status_is(int fence,int expected){
 SyncInfo *s=sync_file_info(fence);
 CHECK(s && s->count && s->status==expected);
 sync_file_info_free(s);
}
static void pending(int fence){
 status_is(fence,0);
 Poll p={fence,1,0};
 CHECK(poll(&p,1,0)==0);
}
// Count /proc/self/fd entries using the same temporary directory fd each time.
static int fd_count(void){
 extern void *opendir(const char*),*readdir(void*);
 extern int closedir(void*);
 void *dir=opendir("/proc/self/fd");
 CHECK(dir);
 int total=0;
 while(readdir(dir))total++;
 CHECK(!closedir(dir));
 return total-3; // ., .. and the temporary directory fd
}
static void producer(void){
 receive(900,0); // let the display process acquire DRM master first
 const Module *mod=0;
 CHECK(!hw_get_module("gralloc",&mod) && mod);
 const Gralloc *g=(const Gralloc*)mod;
 Device *dev=0;
 CHECK(!mod->methods->open(mod,"gpu0",&dev));
 Alloc *a=(Alloc*)dev;
 const Handle *h[2];
 for(int j=0;j<2;j++){
  int stride;
  CHECK(!a->alloc(a,800,1280,5,0x30,&h[j],&stride));
  pitch=h[j]->pitch;
  sendfd(910+j,h[j]->prime);
 }
 // VGEM provides a controllable fence source, separate from scanout storage.
 int vg=open("/dev/dri/card1",2),dma=-1;
 Dumb d={16,16,32};
 CHECK(vg>=0 && !drmIoctl(vg,0xc02064b2,&d));
 CHECK(!drmPrimeHandleToFD(vg,d.handle,02000002,&dma));
 dprintf(1,"PRODUCER pid=%d module=%s VGEM fd=%d\n",getpid(),mod->name,vg);
 int before=fd_count();
 for(U i=1;i<=122;i++){
  U attach[4]={d.handle,1,0,0};
  CHECK(!drmIoctl(vg,0xc0106441,attach));
  struct {U flags; int file;} export={1,-1};
  CHECK(!ioctl(dma,0xc0086202UL,&export) && export.file>=0);
  pending(export.file);
  sendfd(i,export.file);
  close(export.file);
  int release=receive(1000+i,1);
  pending(release); // KMS accepted the unsignaled fence
  void *ptr=0;
  const Handle *slot=h[i&1];
  CHECK(!g->lock(g,slot,0x30,0,0,800,1280,&ptr));
#ifdef HWC_SCENE
  scene(ptr,slot->pitch,i);
#else
  for(U y=0;y<1280;y++){
   U *row=(U*)((char*)ptr+y*slot->pitch);
   for(U x=0;x<800;x++)row[x]=x/100==i%8?0xffc857:((i&1)?0x155e75:0x352660);
  }
#endif
  CHECK(!g->unlock(g,slot));
  U signal[2]={attach[2],0};
  CHECK(!drmIoctl(vg,0x40086442,signal));

  CHECK(!sync_wait(release,3000));
  status_is(release,1);
  close(release); // only the previous scanout buffer may now be reused
 }
 int after=fd_count();
 dprintf(1,"PRODUCER FD before=%d after=%d\n",before,after);
 CHECK(before==after);
 receive(999,0);
 CHECK(!a->release(a,h[0]) && !a->release(a,h[1]) && !dev->close(dev));
 dprintf(1,"PRODUCER release waits=122 clean shutdown\n");
 _exit(0);
}

#include "producer.h"
#include "atomic.h"
static L now(void){
 extern int clock_gettime(int,long*);
 long t[2]; CHECK(!clock_gettime(1,t));
 return t[0]*1000000UL+t[1]/1000;
}
typedef struct {int version;void *blank;void (*flip)(int,U,U,U,void*);} Events;
extern int drmHandleEvent(int,Events*);
static U finished,sequence;
static L stamp;
static void complete(int f,U seq,U sec,U usec,void *cookie){
 CHECK(f==fd && (L)cookie==finished+1);
 finished++;sequence=seq;stamp=sec*1000000UL+usec;
}
void _start(void){
 int pair[2];
 CHECK(!socketpair(1,5,0,pair)); // AF_UNIX SOCK_SEQPACKET
 int child=fork();
 CHECK(child>=0);
 if(!child){close(pair[0]);sock=pair[1];producer();}
 close(pair[1]);sock=pair[0];
 setup();
 CHECK(!drmSetClientCap(fd,3,1));
 sendfd(900,-1);
 U fb[2],crtc=r->crtc[0];
 for(U j=0;j<2;j++){
  int prime=receive(910+j,1);
  U handle;
  CHECK(pitch==3200 && !drmPrimeFDToHandle(fd,prime,&handle));
  CHECK(!drmModeAddFB(fd,800,1280,24,32,pitch,handle,&fb[j]));
  close(prime);
 }
 CHECK(fb[0]!=fb[1] && !drmModeSetCrtc(fd,crtc,fb[0],0,0,&c->id,1,m));
 Planes *list=drmModeGetPlaneResources(fd);
 CHECK(list);
 U plane=0,fbid=0;
 for(U j=0;j<list->count;j++){
  L active=0;
  U key=property(list->ids[j],0xeeeeeeee,"FB_ID",&active);
  if(active==fb[0]){plane=list->ids[j];fbid=key;break;}
 }
 drmModeFreePlaneResources(list);
 CHECK(plane && fbid);
 U in=property(plane,0xeeeeeeee,"IN_FENCE_FD",0);
 U out=property(crtc,0xcccccccc,"OUT_FENCE_PTR",0);
 dprintf(1,"DISPLAY pid=%d child=%d plane=%u FB_ID=%u IN=%u OUT=%u\n",getpid(),child,plane,fbid,in,out);
 CHECK(in && out);
 Events ev={2,0,complete};
 int before=fd_count();
 for(U i=1;i<=122;i++){
  int acquire=receive(i,1),release=-1;
  pending(acquire);
  void *req=drmModeAtomicAlloc();
  CHECK(req && drmModeAtomicAddProperty(req,plane,fbid,fb[i&1])>=0);
  CHECK(drmModeAtomicAddProperty(req,plane,in,acquire)>=0);
  CHECK(drmModeAtomicAddProperty(req,crtc,out,(L)&release)>=0);
  CHECK(!drmModeAtomicCommit(fd,req,0x201,(void*)(L)i) && release>=0);
  drmModeAtomicFree(req);
  pending(release);
  if(i==2){
   int rc=sync_wait(release,30);
   int err=*__errno();
   dprintf(1,"NEGATIVE sync_wait(30ms) rc=%d errno=%d\n",rc,err);
   CHECK(rc==-1 && (err==62 || err==110));
   dprintf(1,"HELD 1\n");sleep(3);
   pending(release);pending(acquire);
  }
  sendfd(1000+i,release);
  CHECK(!sync_wait(acquire,3000) && !sync_wait(release,3000));
  status_is(acquire,1);status_is(release,1);
  close(release);close(acquire);
  Poll p={fd,1,0};
  CHECK(poll(&p,1,3000)==1 && (p.revents&1));
  CHECK(!drmHandleEvent(fd,&ev) && finished==i);
  dprintf(1,"FLIP %u %u %u %lu %lu\n",i,fb[i&1],sequence,stamp,now());
  if(i<=2 || i==122){dprintf(1,"CAPTURE %u\n",i);sleep(3);}
 }
 int after=fd_count();
 dprintf(1,"DISPLAY FD before=%d after=%d\n",before,after);
 CHECK(before==after);
 CHECK(!drmModeSetCrtc(fd,crtc,0,0,0,0,0,0));
 sendfd(999,-1);
 int status;
 CHECK(waitpid(child,&status,0)==child && status==0);
 dprintf(1,"IPC PASS pending=122 acquire=122 release=122 events=122\n");
 _exit(0);
}

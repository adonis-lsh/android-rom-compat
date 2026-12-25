// Android 9 gralloc0 for the QEMU offscreen HWC. No host display or fbdev.
// One shared ashmem region per allocation. Process-local mappings are never serialized.
#include "../kms/lab.h"
#include "../kms/gralloc.h"
extern int ashmem_create_region(const char*,L),ashmem_get_size_region(int),munmap(void*,L),close(int);
extern void *calloc(__SIZE_TYPE__,__SIZE_TYPE__);
extern void free(void*);
extern int pthread_mutex_lock(void*),pthread_mutex_unlock(void*),strcmp(const char*,const char*);
struct Block { Handle h; int magic,width,height,fmt,size; };
typedef struct Block Block;
enum { MAGIC=0x58313041, PROTECTED=0x4000 };
static struct {const Handle *h;void*mem;int bytes;int locks;} maps[1024];
static L mutex[8];
static int valid(const Handle *h){
 if(!h||h->version!=12||h->nfd!=1||h->nint!=6||h->prime<0)return 0;
 const Block *b=(const Block*)h;
 return b->magic==MAGIC && b->size>0 && b->size<=67108864 && ashmem_get_size_region(h->prime)>=b->size;
}
static int reg(const Gralloc*g,const Handle*h){
 if(!valid(h))return -22;
 const Block*b=(const Block*)h;
 pthread_mutex_lock(mutex);
 int slot=-1;
 for(int i=0;i<1024;i++){
  if(maps[i].h==h){pthread_mutex_unlock(mutex);return 0;}
  if(slot<0&&!maps[i].h)slot=i;
 }
 if(slot<0){pthread_mutex_unlock(mutex);return -12;}
 void*p=mmap(0,b->size,3,1,h->prime,0);
 if(p==(void*)-1){pthread_mutex_unlock(mutex);return -12;}
 maps[slot]=(typeof(maps[0])){h,p,b->size,0};
 pthread_mutex_unlock(mutex);return 0;
}
static int unreg(const Gralloc*g,const Handle*h){
 pthread_mutex_lock(mutex);
 for(int i=0;i<1024;i++)if(maps[i].h==h){
  if(maps[i].locks){pthread_mutex_unlock(mutex);return -16;}
  munmap(maps[i].mem,maps[i].bytes);maps[i].h=0;break;
 }
 pthread_mutex_unlock(mutex);return 0;
}
static int lock(const Gralloc*g,const Handle*h,int usage,int x,int y,int w,int height,void**out){
 if(!out||!h||x<0||y<0||w<0||height<0)return -22;
 pthread_mutex_lock(mutex);
 for(int i=0;i<1024;i++)if(maps[i].h==h){
  const Block*b=(const Block*)h;
  if(w>b->width-x||height>b->height-y)break;
  *out=maps[i].mem;maps[i].locks++;pthread_mutex_unlock(mutex);return 0;
 }
 pthread_mutex_unlock(mutex);return -22;
}
static int unlock(const Gralloc*g,const Handle*h){
 pthread_mutex_lock(mutex);
 for(int i=0;i<1024;i++)if(maps[i].h==h&&maps[i].locks){
  maps[i].locks--;pthread_mutex_unlock(mutex);return 0;
 }
 pthread_mutex_unlock(mutex);return -22;
}
static int release(Alloc*a,const Handle*h){
 if(!valid(h))return -22;
 int rc=unreg(0,h);if(rc)return rc;
 close(h->prime);free((void*)h);return 0;
}
static int allocate(Alloc*a,int w,int h,int fmt,int usage,const Handle**out,int*stride){
 if(!out||!stride||w<=0||h<=0||w>16384||h>16384||(usage&PROTECTED))return -22;
 int bytes;
 switch(fmt){
 case 1:case 2:case 5:case 43:bytes=4;break;
 case 3:bytes=3;break;case 4:bytes=2;break;
 case 22:bytes=8;break;case 33:bytes=1;break;default:return -22;
 }
 L size=(L)w*h*bytes;if(size>67108864)return -12;
 int fd=ashmem_create_region("virtlab-frame",size);if(fd<0)return -12;
 Block*b=calloc(1,sizeof(Block));if(!b){close(fd);return -12;}
 *b=(Block){{12,1,6,fd,w},MAGIC,w,h,fmt,(int)size};
 int rc=reg(0,&b->h);if(rc){close(fd);free(b);return rc;}
 *out=&b->h;*stride=w;return 0;
}
static int finish(Device*d){return 0;}
static Alloc dev={.base={.tag=0x48574454,.close=finish},.alloc=allocate,.release=release};
static int start(const Module*m,const char*name,Device**out){
 if(!name||strcmp(name,"gpu0")||!out)return -22;
 dev.base.module=(Module*)m;*out=&dev.base;return 0;
}
static Methods methods={start};
Gralloc HMI={.base={0x48574d54,1,0x100,"gralloc","Offscreen ashmem","Lab",&methods},
 .reg=reg,.unreg=unreg,.lock=lock,.unlock=unlock};

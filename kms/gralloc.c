#include "lab.h"
#include "gralloc.h"
extern int drmPrimeHandleToFD(int,U,U,int*);
extern int close(int),munmap(void*,L),strcmp(const char*,const char*);
typedef struct { Handle h; Dumb d; void *ptr; int locked; } Slot;
static Slot slots[2];
static int producer=-1;
static Slot *find(const Handle *h){
 for(int i=0;i<2;i++)if(slots[i].ptr && h==&slots[i].h)return slots+i;
 return 0;
}
static int release(Alloc *dev,const Handle *h){
 Slot *s=find(h);
 if(!s || s->locked)return -22;
 close(h->prime);
 munmap(s->ptr,s->d.size);
 s->ptr=0;
 return drmIoctl(producer,0xc00464b4,&s->d.handle);
}
static int allocate(Alloc *dev,int w,int h,int format,int usage,const Handle **out,int *stride){
 if(!out||!stride||producer<0||w!=800||h!=1280||format!=5||usage!=0x30)return -22;
 int i=0;
 while(i<2 && slots[i].ptr)i++;
 if(i==2)return -12;
 Slot *s=slots+i;
 Dumb *d=&s->d;
 *d=(Dumb){h,w,32};
 if(drmIoctl(producer,0xc02064b2,d))return -5;
 Map map={d->handle,0,0};
 if(d->pitch<3200 || d->size<d->pitch*1280UL || drmIoctl(producer,0xc01064b3,&map))goto fail;
 void *p=mmap(0,d->size,3,1,producer,map.offset);
 if(p==(void*)-1)goto fail;
 s->h=(Handle){12,1,1,-1,d->pitch};
 if(drmPrimeHandleToFD(producer,d->handle,02000002,&s->h.prime)){
  munmap(p,d->size);goto fail;
 }
 s->ptr=p;
 *out=&s->h;*stride=d->pitch/4;
 return 0;
fail:
 drmIoctl(producer,0xc00464b4,&d->handle);
 return -5;
}
static int lock(const Gralloc *g,const Handle *h,int usage,int x,int y,int w,int height,void **out){
 Slot *s=find(h);
 if(!s||s->locked||usage!=0x30||x||y||w!=800||height!=1280||!out)return -22;
 s->locked=1;*out=s->ptr;return 0;
}
static int unlock(const Gralloc *g,const Handle *h){
 Slot *s=find(h);
 if(!s||!s->locked)return -22;
 s->locked=0;return 0;
}
static int finish(Device *d){
 if(slots[0].ptr||slots[1].ptr)return -16;
 int ret=close(producer);producer=-1;return ret;
}
static Alloc dev={.base={.tag=0x48574454,.close=finish},.alloc=allocate,.release=release};
static int start(const Module *m,const char *name,Device **out){
 if(!name||strcmp(name,"gpu0")||!out||producer>=0)return -22;
 producer=open("/dev/dri/card0",2);
 if(producer<0)return -19;
 dev.base.module=(Module*)m;*out=&dev.base;return 0;
}
static Methods methods={start};
Gralloc HMI={.base={0x48574d54,1,0x100,"gralloc","ROM KMS lab","ROM lab",&methods},
             .lock=lock,.unlock=unlock};

#include "lab.h"
typedef struct { int fd; short events,revents; } PollFD;
typedef struct { long sec,ns; } Time;
typedef struct { U type,sequence; L signal,pad; } Blank;
typedef struct { int version; void *blank; void (*flip)(int,U,U,U,void*); } Events;
extern int drmWaitVBlank(int,Blank*),drmModePageFlip(int,U,U,U,void*),drmHandleEvent(int,Events*);
extern int drmPrimeHandleToFD(int,U,U,int*),drmPrimeFDToHandle(int,int,U*);
extern int timerfd_create(int,int),timerfd_settime(int,int,const Time*,Time*);
extern long read(int,void*,L);
extern int poll(PollFD*,U,int),clock_gettime(int,Time*);
typedef struct { Dumb d; U fb; char *mem; } Buffer;
static Buffer buf[2];
static L done,stamp;
static U sequence;
static L now(void){
 Time t;
 CHECK(!clock_gettime(1,&t));
 return t.sec*1000000000UL+t.ns;
}
static void complete(int f,U seq,U sec,U usec,void *token){
 CHECK(f==fd && (L)token==done+1);
 done=(L)token; sequence=seq; stamp=sec*1000000UL+usec;
}
// The producer owns the CPU mapping. Only the imported handle is scanned out.
#ifdef WITH_GRALLOC
#include "gralloc.h"
static const Handle *handles[2];
static const Gralloc *g;
static Alloc *a;
static void prepare(Buffer *b,int index){
 const Handle *h;
 int stride;
 CHECK(!a->alloc(a,800,1280,5,0x30,&h,&stride));
 handles[index]=h;
 b->d.pitch=h->pitch;
 U imported;
 CHECK(!drmPrimeFDToHandle(fd,h->prime,&imported));
 CHECK(!drmModeAddFB(fd,800,1280,24,32,h->pitch,imported,&b->fb));
 dprintf(1,"GRALLOC prime=%d imported=%u fb=%u stride=%d\n",h->prime,imported,b->fb,stride);
}
#else
static void prepare(Buffer *b,int producer){
 Dumb *d=&b->d;
 d->w=m->w; d->h=m->h; d->bpp=32;
 CHECK(!drmIoctl(producer,0xc02064b2,d));
 Map map={d->handle,0,0};
 CHECK(!drmIoctl(producer,0xc01064b3,&map));
 CHECK(d->pitch>=m->w*4 && d->size>=d->pitch*(L)m->h);
 b->mem=mmap(0,d->size,3,1,producer,map.offset);
 CHECK(b->mem!=(void*)-1);
 int prime=-1;
 U imported=0;
 CHECK(!drmPrimeHandleToFD(producer,d->handle,02000002,&prime));
 CHECK(!drmPrimeFDToHandle(fd,prime,&imported) && imported);
 CHECK(!drmModeAddFB(fd,m->w,m->h,24,32,d->pitch,imported,&b->fb));
 dprintf(1,"SHARED producer=%d prime=%d display=%d fb=%u pitch=%u bytes=%lu\n",
          producer,prime,fd,b->fb,d->pitch,d->size);
}
#endif
static void paint(Buffer *b,U frame){
#ifdef WITH_GRALLOC
 const Handle *h=handles[b-buf];
 void *ptr=0;
 CHECK(!g->lock(g,h,0x30,0,0,800,1280,&ptr));
 b->mem=ptr;
#endif
 for(U y=0;y<m->h;y++){
  U *row=(U*)(b->mem+y*b->d.pitch);
  for(U x=0;x<m->w;x++)
   row[x]=(x/100==frame%8)?0xffc857:((frame&1)?0x155e75:0x352660);
 }
#ifdef WITH_GRALLOC
 CHECK(!g->unlock(g,h));
 b->mem=0;
#endif
}
void _start(void){
 setup();
#ifdef WITH_GRALLOC
 const Module *mod=0;
 CHECK(!hw_get_module("gralloc",&mod) && mod);
 dprintf(1,"module=%s\n",mod->name);
 g=(const Gralloc*)mod;
 Device *dev=0;
 CHECK(!mod->methods->open(mod,"gpu0",&dev));
 a=(Alloc*)dev;
 prepare(buf,0);prepare(buf+1,1);
#else
 int producer=open("/dev/dri/card0",2);
 CHECK(producer>=0 && producer!=fd);
 prepare(buf,producer);prepare(buf+1,producer);
#endif
 CHECK(buf[0].fb!=buf[1].fb);
 paint(buf,0);
 CHECK(!drmModeSetCrtc(fd,r->crtc[0],buf[0].fb,0,0,&c->id,1,m));
 for(U i=0;i<3;i++){
  Blank v={1,1,0,0};
  L t=now();
  int rc=drmWaitVBlank(fd,&v);
  int err=rc?*__errno():0;
  dprintf(1,"VBLANK rc=%d errno=%d seq=%u elapsed_us=%lu\n",rc,err,v.sequence,(now()-t)/1000);
  if(rc)break;
 }
 Events ev={2,0,complete};
 int timer=timerfd_create(1,0);
 CHECK(timer>=0);
 L ticks=0,missed=0;
 for(L i=1;i<=122;i++){
  Buffer *b=buf+(i&1);
  paint(b,i);
  if(i==3){
   Time spec[2]={{0,16666667},{0,16666667}};
   CHECK(!timerfd_settime(timer,0,spec,0));
  }
  if(i>=3){
   L elapsed;
   CHECK(read(timer,&elapsed,sizeof elapsed)==sizeof elapsed && elapsed>0);
   ticks+=elapsed; missed+=elapsed-1;
  }
  CHECK(!drmModePageFlip(fd,r->crtc[0],b->fb,1,(void*)i));
  PollFD p={fd,1,0};
  CHECK(poll(&p,1,2000)==1 && (p.revents&1));
  CHECK(!drmHandleEvent(fd,&ev) && done==i);
  dprintf(1,"FLIP %lu %u %u %lu %lu\n",i,b->fb,sequence,stamp,now()/1000);
  if(i<=2 || i==122){dprintf(1,"CAPTURE %lu\n",i);sleep(3);}
 }
 dprintf(1,"SOFT_TIMER ticks=%lu missed=%lu\n",ticks,missed);
#ifdef WITH_GRALLOC
 CHECK(!a->release(a,handles[0]) && !a->release(a,handles[1]) && !dev->close(dev));
 dprintf(1,"GRALLOC clean shutdown\n");
#endif
 _exit(0);
}

#include "lab.h"
#include "gralloc.h"
extern int drmPrimeFDToHandle(int,int,U*);
void _start(void){
 setup();
 const Module *mod=0;
 int ret=hw_get_module("gralloc",&mod);
 dprintf(1,"hw_get_module ret=%d\n",ret);
 CHECK(!ret && mod && mod->tag==0x48574d54);
 dprintf(1,"module=%s\n",mod->name);
 const Gralloc *g=(const Gralloc*)mod;
 Device *dev=0;
 CHECK(!mod->methods->open(mod,"gpu0",&dev));
 Alloc *a=(Alloc*)dev;
 const Handle *h=0,*b=0,*third=0;
 int stride;
 CHECK(a->alloc(a,800,1280,99,0x30,&h,&stride)==-22);
 CHECK(!a->alloc(a,800,1280,5,0x30,&h,&stride));
 CHECK(!a->alloc(a,800,1280,5,0x30,&b,&stride));
 CHECK(a->alloc(a,800,1280,5,0x30,&third,&stride)==-12);
 void *p=0;
 CHECK(!g->lock(g,h,0x30,0,0,800,1280,&p));
 CHECK(a->release(a,h)==-22 && dev->close(dev)==-16);
 U colors[]={0xef5350,0xffca28,0x26a69a,0x4285f4};
 for(U y=0;y<1280;y++){
  U *row=(U*)((char*)p+y*h->pitch);
  for(U x=0;x<800;x++){
   U rgb=(x<8||x>=792||y<8||y>=1272)?0xffffff:colors[(x/200+y/320)%4];
   row[x]=rgb|0xff000000;
  }
 }
 CHECK(!g->unlock(g,h));
 CHECK(g->unlock(g,h)==-22);
 U imported,fb;
 extern int drmModeAddFB2(int,U,U,U,const U*,const U*,const U*,U*,U);
 CHECK(!drmPrimeFDToHandle(fd,h->prime,&imported));
 U handles[4]={imported},pitches[4]={h->pitch},offsets[4]={0};
 ret=drmModeAddFB2(fd,800,1280,0x34325258,handles,pitches,offsets,&fb,0);
 dprintf(1,"AddFB2 XR24 ret=%d\n",ret);
 if(ret)CHECK(!drmModeAddFB(fd,800,1280,24,32,h->pitch,imported,&fb));
 CHECK(!drmModeSetCrtc(fd,r->crtc[0],fb,0,0,&c->id,1,m));
 dprintf(1,"FRAME_READY bgra stride=%d fb=%u\n",h->pitch/4,fb);
 sleep(5);
 CHECK(!a->release(a,h) && !a->release(a,b) && !dev->close(dev));
 dprintf(1,"GRALLOC clean shutdown\n");
 _exit(0);
}

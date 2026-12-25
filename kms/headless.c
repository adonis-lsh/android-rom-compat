// Android 9 HWC2 offscreen test sink. CLIENT composition; no physical scanout.
#include "lab.h"
#ifndef PANEL_W
#define PANEL_W 800
#define PANEL_H 1280
#endif
#include "gralloc.h"
#include "hwc.h"
extern int strcmp(const char*,const char*),close(int),usleep(unsigned);
extern int pthread_create(L*,void*,void*(*)(void*),void*);
extern long long systemTime(int);
extern int clock_gettime(int,long*);
static int types[64],valid;
#ifdef LAB_PANEL
#include "../display/output.h"
#define HIT(i) __atomic_fetch_or(&calls,(i),__ATOMIC_RELAXED)
#else
#define HIT(i) ((void)0)
#endif
static int screen(Hwc*d,L id,L *layer){
 HIT(1);if(id)return DISPLAY;
 for(int i=0;i<64;i++)if(!types[i]){types[i]=CLIENT;*layer=i+1;valid=0;return OK;}
 return RESOURCES;
}
static int drop(Hwc*d,L id,L layer){
 if(id||!layer||layer>64)return LAYER;
 types[layer-1]=0;valid=0;return OK;
}
static int settype(Hwc*d,L id,L layer,int t){
 if(id||!layer||layer>64||!types[layer-1])return LAYER;
 HIT(2);types[layer-1]=t;valid=0;return OK;
}
static int changed(Hwc*d,L id,U*n,L*layers,int*want){
 if(id)return DISPLAY;
 U k=0;
 for(int i=0;i<64;i++)if(types[i]&&types[i]!=CLIENT){
   if(layers&&want){if(k>=*n)break;layers[k]=i+1;want[k]=CLIENT;} k++;
 }
 *n=k;return OK;
}
static int validate(Hwc*d,L id,U*n,U*request){
 if(id)return DISPLAY;
 HIT(4);changed(d,id,n,0,0);*request=0;valid=1;return *n?CHANGES:OK;
}
static int accept(Hwc*d,L id){
 for(int i=0;i<64;i++)if(types[i])types[i]=CLIENT;
 return id?DISPLAY:OK;
}
static int attr(Hwc*d,L id,U config,int key,int*v){
 if(id||config)return CONFIG;
 switch(key){case 1:*v=PANEL_W;break;case 2:*v=PANEL_H;break;case 3:*v=16666667;break;
 case 4: case 5:*v=160000;break;default:return PARAM;}
 return OK;
}
static int target(Hwc*d,L id,const Handle*h,int fence,int space,Region damage){
#ifdef LAB_PANEL
 HIT(8);if(!id)scanout(h,fence);
#endif
 if(fence>=0)close(fence);
 return id?DISPLAY:OK;
}
static int present(Hwc*d,L id,int*fence){
 HIT(16);*fence=-1;
 if(id)return DISPLAY;
#ifdef LAB_PANEL
 // A skip-validate present is invalid until CLIENT composition has been negotiated.
 if(!valid)return UNVALIDATED;
 valid=0;
#endif
 return OK;
}
static void caps(Hwc*d,U*n,int*values){*n=0;}
#include "display.h"
typedef void (*Tick)(void*,L,long long);
static Tick tick;
static void *cookie;
static int enabled,started;
static void* timing(void* unused){
 for(;;){
  usleep(16667);
  Tick fn=__atomic_load_n(&tick,__ATOMIC_ACQUIRE);
  if(fn && __atomic_load_n(&enabled,__ATOMIC_ACQUIRE)){
   HIT(32);
    long ts[2];clock_gettime(1,ts);
    fn(__atomic_load_n(&cookie,__ATOMIC_ACQUIRE),0,ts[0]*1000000000LL+ts[1]);
  }
 }
}
static int listen(Hwc*d,int t,void*data,Fn fn){
 if(t!=3)return callback(d,t,data,fn);
 __atomic_store_n(&cookie,data,__ATOMIC_RELEASE);
 __atomic_store_n(&tick,(Tick)fn,__ATOMIC_RELEASE);
 if(!started&&fn){L thread;if(pthread_create(&thread,0,timing,0))return RESOURCES;started=1;}
 return OK;
}
static int toggle(Hwc*d,L id,int mode){
 if(id)return DISPLAY;
 __atomic_store_n(&enabled,mode==1,__ATOMIC_RELEASE);return OK;
}
static Fn dispatch(Hwc*d,int key){
 switch(key){
 case ACCEPT:return (Fn)accept;case CREATE:return (Fn)screen;case DESTROY:return (Fn)drop;
 case GET_CHANGES:return (Fn)changed;case ATTR:return (Fn)attr;case PRESENT:return (Fn)present;
 case TARGET:return (Fn)target;case COMPOSITION:return (Fn)settype;case VALIDATE:return (Fn)validate;
 case 21:return (Fn)listen;case 42:return (Fn)toggle;
 default:return display_fn(key);}
}
static int finish(Device*d){__atomic_store_n(&enabled,0,__ATOMIC_RELEASE);return 0;}
static Hwc hw={{.tag=0x48574454,.version=0x02000001,.close=finish},caps,dispatch};
static int start(const Module*mod,const char*name,Device**result){
 if(strcmp(name,"composer"))return -22;
#ifdef LAB_PANEL
 start_output();
#endif
 hw.common.module=(Module*)mod;*result=&hw.common;return 0;
}
static Methods methods={start};
Module HMI={0x48574d54,1,0x100,"hwcomposer","QEMU offscreen","ROM lab",&methods};

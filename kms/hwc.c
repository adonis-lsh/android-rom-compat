// Single virtual display, two CLIENT layers, opaque BGRA client target.
// Lab device only. No HIDL service, hotplug or hardware vsync.
#include "lab.h"
#include "gralloc.h"
#include "hwc.h"
#include "atomic.h"
extern int close(int),dup(int),strcmp(const char*,const char*);
extern int drmPrimeFDToHandle(int,int,U*),drmSetClientCap(int,L,L);
extern void drmModeFreeResources(Resources*),drmModeFreeConnector(Connector*);
static U plane,fbid,in,out,crtc,handles[2],fbs[2],next;
static int types[2],valid,acquire=-1;
static int create(Hwc *dev,L display,L *id){
 if(display)return DISPLAY;
 for(U i=0;i<2;i++)if(!types[i]){types[i]=CLIENT;*id=i+1;valid=0;return OK;}
 return RESOURCES;
}
static int composition(Hwc *dev,L display,L id,int type){
 if(display)return DISPLAY;
 if(id<1||id>2||!types[id-1])return LAYER;
 if(type!=DEVICE && type!=CLIENT)return UNSUPPORTED;
 types[id-1]=type;valid=0;return OK;
}
static int destroy(Hwc *dev,L display,L id){
 int err=composition(dev,display,id,CLIENT);
 if(!err)types[id-1]=0;
 return err;
}
static int validate(Hwc *dev,L display,U *n,U *requests){
 if(display)return DISPLAY;
 *n=(types[0]==DEVICE)+(types[1]==DEVICE);
 *requests=0;valid=*n?1:2;
 return *n?CHANGES:OK;
}
static int changes(Hwc *dev,L display,U *n,L *ids,int *suggested){
 if(display)return DISPLAY;
 if(!valid)return UNVALIDATED;
 U k=0;
 for(U i=0;i<2;i++)if(types[i]==DEVICE){
  if(ids&&suggested){if(k>=*n)break;ids[k]=i+1;suggested[k]=CLIENT;}
  k++;
 }
 *n=k;return OK;
}
static int accept(Hwc *dev,L display){
 if(display)return DISPLAY;
 if(!valid)return UNVALIDATED;
 for(U i=0;i<2;i++)if(types[i])types[i]=CLIENT;
 valid=2;return OK;
}
static int attr(Hwc *dev,L display,U config,int key,int *value){
 if(display)return DISPLAY;
 if(config)return CONFIG;
 if(key==3){*value=16666667;return OK;}
 if(key!=1 && key!=2)return PARAM;
 *value=key==1?m->w:m->h;return OK;
}
static int target(Hwc *dev,L display,const Handle *h,int fence,int space,Region damage){
 if(display)return DISPLAY;
 if(!h||h->version!=12||h->nfd!=1||h->nint!=1||h->pitch!=3200||space)return PARAM;
 U handle;
 if(drmPrimeFDToHandle(fd,h->prime,&handle))return RESOURCES;
 U j=0;
 while(j<2 && handles[j] && handles[j]!=handle)j++;
 if(j==2)return RESOURCES;
 if(!handles[j]){
  if(drmModeAddFB(fd,800,1280,24,32,h->pitch,handle,&fbs[j]))return RESOURCES;
  handles[j]=handle;
 }
 int copy=fence<0?-1:dup(fence);
 if(fence>=0 && copy<0)return RESOURCES;
 if(acquire>=0)close(acquire);
 acquire=copy;next=fbs[j];return OK;
}
static int present(Hwc *dev,L display,int *fence){
 if(display)return DISPLAY;
 if(valid!=2)return UNVALIDATED;
 if(!next||!fence)return PARAM;
 *fence=-1;
 void *req=drmModeAtomicAlloc();
 if(!req)return RESOURCES;
 int err=drmModeAtomicAddProperty(req,plane,fbid,next)<0 ||
         drmModeAtomicAddProperty(req,plane,in,(L)(long)acquire)<0 ||
         drmModeAtomicAddProperty(req,crtc,out,(L)fence)<0 ||
         drmModeAtomicCommit(fd,req,0x200,0);
 drmModeAtomicFree(req);
 if(acquire>=0)close(acquire);
 acquire=-1;next=0;valid=0;
 return err||*fence<0?RESOURCES:OK;
}
static void caps(Hwc *dev,U *count,int *values){*count=0;}
#include "display.h"
static Fn get(Hwc *dev,int key){
 switch(key){
 case CREATE:return (Fn)create;
 case DESTROY:return (Fn)destroy;
 case COMPOSITION:return (Fn)composition;
 case VALIDATE:return (Fn)validate;
 case GET_CHANGES:return (Fn)changes;
 case ACCEPT:return (Fn)accept;
 case ATTR:return (Fn)attr;
 case TARGET:return (Fn)target;
 case PRESENT:return (Fn)present;
 default:return display_fn(key);
 }
}
static int finish(Device *d){
 if(acquire>=0)close(acquire);
 int rc=drmModeSetCrtc(fd,crtc,0,0,0,0,0,0);
 drmModeFreeConnector(c);drmModeFreeResources(r);
 close(fd);return rc;
}
static Hwc hw={{.tag=0x48574454,.version=0x02000001,.close=finish},caps,get};
static int start(const Module *mod,const char *name,Device **result){
 if(strcmp(name,"composer"))return -22;
 setup();
 CHECK(!drmSetClientCap(fd,3,1));
 crtc=r->crtc[0];
 Dumb blank={1280,800,32}; U black;
 CHECK(!drmIoctl(fd,0xc02064b2,&blank));
 CHECK(!drmModeAddFB(fd,800,1280,24,32,blank.pitch,blank.handle,&black));
 CHECK(!drmModeSetCrtc(fd,crtc,black,0,0,&c->id,1,m));
 Planes *list=drmModeGetPlaneResources(fd);
 CHECK(list);
 for(U j=0;j<list->count;j++){
  L active=0;
  U key=property(list->ids[j],0xeeeeeeee,"FB_ID",&active);
  if(active==black){plane=list->ids[j];fbid=key;break;}
 }
 drmModeFreePlaneResources(list);
 CHECK(plane && fbid);
 in=property(plane,0xeeeeeeee,"IN_FENCE_FD",0);
 out=property(crtc,0xcccccccc,"OUT_FENCE_PTR",0);
 CHECK(in && out);
 hw.common.module=(Module*)mod;*result=&hw.common;
 return 0;
}
static Methods methods={start};
Module HMI={0x48574d54,1,0x100,"hwcomposer","ROM KMS CLIENT lab","ROM lab",&methods};

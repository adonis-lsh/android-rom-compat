#define HWC_SCENE
#include "producer.h"
#include "hwc.h"
#define METHOD(name,code,...) int (*name)(Hwc*,L,##__VA_ARGS__)=(void*)hw->get(hw,code); CHECK(name)
static int connected;
static void hotplug(void *data,L display,int state){
 CHECK(data==&connected && !display && state==1);
 connected++;
}
void _start(void){
 int pair[2];CHECK(!socketpair(1,5,0,pair));
 int child=fork();CHECK(child>=0);
 if(!child){close(pair[0]);sock=pair[1];producer();}
 close(pair[1]);sock=pair[0];
 const Module *mod=0;
 CHECK(!hw_get_module("hwcomposer",&mod) && mod);
 Device *device=0;
 CHECK(!mod->methods->open(mod,"composer",&device) && device);
 Hwc *hw=(Hwc*)device;
 dprintf(1,"HWC2 module=%s version=%x pid=%d\n",mod->name,device->version,getpid());
 CHECK(device->version>>24==2);
 U required=0;
 for(int k=1;k<=43;k++){
  if(k==34)continue;
  CHECK(hw->get(hw,k));required++;
 }
 CHECK(!hw->get(hw,34));
 int (*reg)(Hwc*,int,void*,Fn)=(void*)hw->get(hw,21);
 CHECK(!reg(hw,1,&connected,(Fn)hotplug)&&connected==1);
 METHOD(get_configs,12,U*,U*);
 METHOD(get_support,9,U,U,int,int);
 METHOD(get_vsync,42,int);
 U count=1,config=99;
 CHECK(!get_configs(hw,0,&count,&config)&&count==1&&!config);
 CHECK(!get_support(hw,0,800,1280,5,0));
 CHECK(get_support(hw,0,800,1280,1,0)==UNSUPPORTED);
 CHECK(get_vsync(hw,0,1)==UNSUPPORTED);
 dprintf(1,"Pie HWC dispatch=%u hotplug=%d BGRA supported, RGBA and VSync unsupported\n",required,connected);
 METHOD(create,CREATE,L*);
 METHOD(destroy,DESTROY,L);
 METHOD(comp,COMPOSITION,L,int);
 METHOD(validate,VALIDATE,U*,U*);
 METHOD(changes,GET_CHANGES,U*,L*,int*);
 METHOD(accept,ACCEPT);
 METHOD(attr,ATTR,U,int,int*);
 METHOD(target,TARGET,const Handle*,int,int,Region);
 METHOD(present,PRESENT,int*);
 L layers[2],ids[2];int types[2],fence,w,h;U n,requests;
 CHECK(!attr(hw,0,0,1,&w)&&!attr(hw,0,0,2,&h)&&w==800&&h==1280);
 CHECK(present(hw,0,&fence)==UNVALIDATED && accept(hw,0)==UNVALIDATED);
 CHECK(create(hw,1,layers)==DISPLAY && comp(hw,0,42,DEVICE)==LAYER);
 for(int j=0;j<2;j++){
  CHECK(!create(hw,0,layers+j));
  CHECK(!comp(hw,0,layers[j],DEVICE));
 }
 CHECK(validate(hw,0,&n,&requests)==CHANGES && n==2 && !requests);
 CHECK(!changes(hw,0,&n,ids,types)&&n==2);
 CHECK(ids[0]==layers[0] && ids[1]==layers[1] && types[0]==CLIENT && types[1]==CLIENT);
 CHECK(present(hw,0,&fence)==UNVALIDATED);
 CHECK(!accept(hw,0));
 dprintf(1,"HWC2 %dx%d DEVICE->CLIENT layers=2 validation negatives PASS\n",w,h);
 sendfd(900,-1);
 Handle slots[2];
 for(U j=0;j<2;j++){
  int prime=receive(910+j,1);
  slots[j]=(Handle){12,1,1,prime,pitch};
 }
 int before=fd_count();
 for(U i=1;i<=122;i++){
  int acquire=receive(i,1);
  pending(acquire);
  CHECK(!validate(hw,0,&n,&requests)&&!n&&!requests);
  CHECK(!target(hw,0,&slots[i&1],acquire,0,(Region){0}));
  close(acquire);
  CHECK(!present(hw,0,&fence) && fence>=0);
  pending(fence);
  if(i==2){
   CHECK(sync_wait(fence,30)==-1);
   dprintf(1,"HELD 1\n");sleep(3);pending(fence);
  }
  sendfd(1000+i,fence);
  CHECK(!sync_wait(fence,3000));
  status_is(fence,1);close(fence);
  if(i==1 || i==2 || i==122){dprintf(1,"CAPTURE %u\n",i);sleep(3);}
 }
 int after=fd_count();CHECK(before==after);
 for(int j=0;j<2;j++){CHECK(!destroy(hw,0,layers[j]));close(slots[j].prime);}
 CHECK(!device->close(device));
 sendfd(999,-1);int status;
 CHECK(waitpid(child,&status,0)==child && status==0);
 dprintf(1,"HWC2 PASS presents=122 fences=122 fd=%d/%d\n",before,after);
 _exit(0);
}

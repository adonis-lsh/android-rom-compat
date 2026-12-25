// Host ABI checks for the offscreen test sink. Does not boot Android.
#include "headless.c"
#define VERIFY(x) do { if(!(x)) return __LINE__; } while (0)
static int hotplugged;
static void plug(void *ctx,L display,int connected){hotplugged=connected;}
int main(void){
 Device *device=0;
 VERIFY(!start(&HMI,"composer",&device));
 Hwc *d=(Hwc*)device;
 VERIFY(!listen(d,1,0,(Fn)plug)&&hotplugged);
 int v=0;
 VERIFY(!attr(d,0,0,1,&v)&&v==800);
 VERIFY(!attr(d,0,0,2,&v)&&v==1280);
 L ids[64],other=0;
 for(int i=0;i<64;i++){
   VERIFY(!screen(d,0,&ids[i]));
   VERIFY(!settype(d,0,ids[i],DEVICE));
   VERIFY(!state(0,ids[i]));
 }
 VERIFY(screen(d,0,&other)==RESOURCES);
 U n=0,req=1;
 VERIFY(validate(d,0,&n,&req)==CHANGES&&n==64&&!req);
 VERIFY(!accept(d,0));
 VERIFY(!validate(d,0,&n,&req)&&n==0);
 for(int i=0;i<64;i++)VERIFY(!drop(d,0,ids[i]));
 VERIFY(!finish(device));
 return 0;
}

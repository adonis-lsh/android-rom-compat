#include "lab.h"
void _start(void){
 setup();
 Dumb d={m->h,m->w,32};
 CHECK(!drmIoctl(fd,0xc02064b2,&d));
 Map map={d.handle,0,0};
 CHECK(!drmIoctl(fd,0xc01064b3,&map));
 CHECK(d.pitch>=m->w*4 && d.size>=d.pitch*(L)m->h);
 char *mem=mmap(0,d.size,3,1,fd,map.offset);
 CHECK(mem!=(void*)-1);
 U colors[]={0xef5350,0xffca28,0x26a69a,0x4285f4};
 for(U y=0;y<m->h;y++){
  U *row=(U*)(mem+y*d.pitch);
  for(U x=0;x<m->w;x++)row[x]=(x<8||x>=792||y<8||y>=1272)?0xffffff:colors[(x/200+y/320)%4];
 }
 U fb;
 CHECK(!drmModeAddFB(fd,m->w,m->h,24,32,d.pitch,d.handle,&fb));
 CHECK(!drmModeSetCrtc(fd,r->crtc[0],fb,0,0,&c->id,1,m));
 dprintf(1,"FRAME_READY pitch=%u size=%lu fb=%u\n",d.pitch,d.size,fb);
 sleep(6);
 _exit(0);
}

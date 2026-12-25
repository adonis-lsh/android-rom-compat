// ARM64 bionic, selected public libdrm ABI. Only run in the QEMU lab.
typedef unsigned U;
typedef unsigned long L;
typedef unsigned short H;
typedef struct { U clock; H w,hs,he,ht,skew,h,vs,ve,vt,scan; U refresh,flags,type; char name[32]; } Mode;
typedef struct { int nf; U *fb; int nc; U *crtc; int nn; U *conn; } Resources;
typedef struct { U id,encoder,type,index,state,mmw,mmh,subpixel; int count; Mode *modes; } Connector;
typedef struct { U h,w,bpp,flags,handle,pitch; L size; } Dumb;
typedef struct { U handle,pad; L offset; } Map;
extern int open(const char*,int,...),dprintf(int,const char*,...),*__errno(void);
extern void *mmap(void*,L,int,int,int,long);
extern void _exit(int) __attribute__((noreturn));
extern int sleep(int),drmIoctl(int,L,void*),drmGetCap(int,L,L*);
extern Resources *drmModeGetResources(int);
extern Connector *drmModeGetConnector(int,U);
extern int drmModeAddFB(int,U,U,unsigned char,unsigned char,U,U,U*);
extern int drmModeSetCrtc(int,U,U,U,U,U*,int,Mode*);
#define CHECK(x) do { if(!(x)){dprintf(1,"FAIL %s errno=%d\n",#x,*__errno());_exit(1);} }while(0)
void _start(void){
 int fd=open("/dev/dri/card0",2);
 CHECK(fd>=0);
 L cap=0;
 CHECK(!drmGetCap(fd,1,&cap) && cap);
 Resources *r=drmModeGetResources(fd);
 CHECK(r && r->nc==1 && r->nn==1);
 Connector *c=drmModeGetConnector(fd,r->conn[0]);
 CHECK(c && c->state==1 && c->count);
 Mode *m=c->modes;
 for(int i=0;i<c->count;i++) if(c->modes[i].w==800 && c->modes[i].h==1280)m=c->modes+i;
 dprintf(1,"DRM dumb=%lu modes=%d selected=%ux%u crtc=%u connector=%u\n",cap,c->count,m->w,m->h,r->crtc[0],c->id);
 CHECK(m->w==800 && m->h==1280);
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

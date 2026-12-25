// Test through the unmodified Pie EGL/GLES dispatchers, not a direct vendor call.
typedef void *P;
extern int dprintf(int,const char*,...);
extern void _exit(int) __attribute__((noreturn));
extern P eglGetDisplay(P),eglCreateContext(P,P,P,const int*),eglCreatePbufferSurface(P,P,const int*);
extern int eglInitialize(P,int*,int*),eglGetError(void),eglChooseConfig(P,const int*,P*,int,int*),eglMakeCurrent(P,P,P,P);
extern const char *glGetString(unsigned);
extern void glClearColor(float,float,float,float),glClear(unsigned),glReadPixels(int,int,int,int,unsigned,unsigned,void*);
extern unsigned glGetError(void);
#define OK(x) do{if(!(x)){dprintf(1,"EGL_FAIL %s err=%x\n",#x,eglGetError());_exit(2);}}while(0)
void _start(void){
 P d=eglGetDisplay(0),config=0;
 int a=0,b=0,n=0;
 OK(d);OK(eglInitialize(d,&a,&b));
 dprintf(1,"EGL initialized %d.%d\n",a,b);
 int attrs[]={0x3033,1,0x3040,4,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3038};
 OK(eglChooseConfig(d,attrs,&config,1,&n)&&n);
 int ca[]={0x3098,2,0x3038},pa[]={0x3057,16,0x3056,16,0x3038};
 P ctx=eglCreateContext(d,config,0,ca);OK(ctx);
 P s=eglCreatePbufferSurface(d,config,pa);OK(s);
 OK(eglMakeCurrent(d,s,s,ctx));
 dprintf(1,"GL renderer=%s version=%s\n",glGetString(0x1f01),glGetString(0x1f02));
 unsigned pixels[256];
 for(int k=0;k<2;k++){
  glClearColor(1-k,k,1,1);glClear(0x4000);
  glReadPixels(0,0,16,16,0x1908,0x1401,pixels);
  OK(!glGetError());
  for(int j=0;j<256;j++)OK(pixels[j]==(k?0xffffff00u:0xffff00ffu));
 }
 dprintf(1,"EGL_PASS 512 RGBA pixel checks\n");
 _exit(0);
}

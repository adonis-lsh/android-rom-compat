// Only the synthetic board's HWC client target, RGBA. No layers or guest RAM.
extern long write(int,const void*,L);
extern int ioctl(int,U,...);
extern int munmap(void*,L);
extern void *memcpy(void*,const void*,L);
static struct { char magic[8]; U pixels[PANEL_W*PANEL_H]; } frame = {{'X','1','0','A','R','G','B','A'}};
static int busy, thread_ok;
static int stage,calls;
struct Wait {int fd;short events,revents;};
extern int poll(struct Wait*,U,int);
static void status(int state){__atomic_store_n(&stage,state,__ATOMIC_RELEASE);}
static void* output_loop(void*arg){
 int port=-1, previous=-1, reported=-1;
 for(;;){
  if(port<0){
   port=open("/dev/vport4p1",1|0x80000);
   if(port<0){usleep(1000000); continue;}
   write(port,"X10A-ONLINE\n",12);
  }
  int seen=__atomic_load_n(&calls,__ATOMIC_RELAXED);
  if(seen!=reported){dprintf(port,"CALLS%03d",seen);reported=seen;}
  int now=__atomic_load_n(&stage,__ATOMIC_ACQUIRE);
  if(now!=previous){dprintf(port,"STAGE%03d",now); previous=now;}
  if(!__atomic_load_n(&busy,__ATOMIC_ACQUIRE)){usleep(80000);continue;}
  L pos=0;
  while(pos<sizeof(frame)){
   long n=write(port,((char*)&frame)+pos,sizeof(frame)-pos);
   if(n<=0){close(port);port=-1;break;}
   pos+=n;
  }
  __atomic_store_n(&busy,0,__ATOMIC_RELEASE);
 }
}
static void start_output(void){
 if(!thread_ok){L t;thread_ok=!pthread_create(&t,0,output_loop,0);}
}
static void scanout(const Handle*h,int fence){
 start_output();
 if(__atomic_load_n(&busy,__ATOMIC_ACQUIRE))return;
 if(!h||h->nfd<1||h->prime<0){status(1);return;}
 if(fence>=0){
  struct Wait f={fence,1,0};
  if(poll(&f,1,20)<=0){status(2);return;}
 }
 // Android default gralloc uses one ashmem FD, tightly packed for these aligned widths.
 L bytes=sizeof(frame.pixels);
 if(ioctl(h->prime,0x7704)<(int)bytes){status(3);return;} // ASHMEM_GET_SIZE
 void*ptr=mmap(0,bytes,1,1,h->prime,0);
 if(ptr==(void*)-1){status(4);return;}
 status(5);
 memcpy(frame.pixels,ptr,bytes);
 munmap(ptr,bytes);
 __atomic_store_n(&busy,1,__ATOMIC_RELEASE);
}

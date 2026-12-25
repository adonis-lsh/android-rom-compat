// Host-only functional test of the lab allocator. Linux memfd substitutes for ashmem.
#define __errno __errno_location
#include "linear.c"
extern int memfd_create(const char*,U),ftruncate(int,long),dup(int);
extern long lseek(int,long,int);
int ashmem_create_region(const char *name,L size){
 int fd=memfd_create(name,1);
 if(fd<0||ftruncate(fd,size))return -1;
 return fd;
}
int ashmem_get_size_region(int fd){return lseek(fd,0,2);}
int main(void){
 const Handle*h=0;int stride;void*a,*b;
 CHECK(allocate(0,1280,800,1,PROTECTED,&h,&stride)==-22);
 CHECK(allocate(0,16384,16384,1,0,&h,&stride)==-12);
 for(int i=0;i<12;i++){
  CHECK(!allocate(0,1280,800,1,0,&h,&stride));
  CHECK(stride==1280 && h->nint==6 && h->nfd==1);
  Block other=*(const Block*)h;
  other.h.prime=dup(h->prime);
  CHECK(!reg(0,&other.h));
  CHECK(lock(0,h,0,0,0,1281,800,&a)==-22);
  CHECK(!lock(0,h,0,0,0,1280,800,&a));
  CHECK(!lock(0,&other.h,0,0,0,1280,800,&b));
  CHECK(a!=b);
  ((U*)a)[1280*800-1]=0xffc2e3ca;
  CHECK(((U*)b)[1280*800-1]==0xffc2e3ca);
  CHECK(release(0,h)==-16);
  CHECK(!unlock(0,h)&&!unlock(0,&other.h));
  CHECK(!unreg(0,&other.h));close(other.h.prime);
  CHECK(!release(0,h));
 }
 dprintf(1,"PASS 12 allocate/import/write/read/release cycles, bounds and protected buffer refusal\n");
 return 0;
}

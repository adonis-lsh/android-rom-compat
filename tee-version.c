// Freestanding AArch64 initramfs probe. Check the public version and allocate one temporary shared buffer.
#include <linux/tee.h>
static long call(long nr,long a,long b,long c){
    register long r0 asm("x0")=a, r1 asm("x1")=b, r2 asm("x2")=c, r8 asm("x8")=nr;
    asm volatile("svc 0":"+r"(r0):"r"(r1),"r"(r2),"r"(r8):"memory");
    return r0;
}
void _start(void){
    struct tee_ioctl_version_data v;
    long fd=call(56,-100,(long)"/dev/tee0",2);
    long ok=fd>=0 && call(29,fd,TEE_IOC_VERSION,(long)&v)==0 && v.impl_id==TEE_IMPL_ID_OPTEE;
    if (!ok) call(93,1,0,0);
    struct tee_ioctl_shm_alloc_data shm={.size=4096};
    long buffer=call(29,fd,TEE_IOC_SHM_ALLOC,(long)&shm);
    call(93,buffer<0 || shm.size<4096 ? 2 : 0,0,0);
}

// Invoke the Pie SDK passthrough factory; the returned interface lives until process exit.
extern void *dlopen(const char*,int),*dlsym(void*,const char*);
extern const char *dlerror(void);
extern int dprintf(int,const char*,...);
extern void _exit(int) __attribute__((noreturn));
void _start(void){
 void *lib=dlopen("/vendor/lib64/hw/android.hardware.graphics.composer@2.1-impl.so",2);
 if(!lib){dprintf(1,"factory dlopen: %s\n",dlerror());_exit(2);}
 void *(*fetch)(const char*)=dlsym(lib,"HIDL_FETCH_IComposer");
 if(!fetch)_exit(3);
 void *obj=fetch("default");
 dprintf(1,"Pie HIDL_FETCH_IComposer default returned %s\n",obj?"interface":"null");
 _exit(obj?0:4);
}

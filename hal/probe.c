// Minimal bionic PIE. The linker initializes libc before entry.
// Resolve HAL_MODULE_INFO_SYM, never call a device method.
extern void *dlopen(const char *, int);
extern void *dlsym(void *, const char *);
extern const char *dlerror(void);
extern int dprintf(int, const char *, ...);
extern void _exit(int) __attribute__((noreturn));
__attribute__((naked)) void _start(void) {
#ifdef __aarch64__
    __asm__("mov x0, sp\nb probe");
#else
    __asm__("mov r0, sp\nb probe");
#endif
}
void probe(unsigned long *sp) {
    char **argv=(char **)(sp+1);
    if (*sp!=3) _exit(10);
    void *h=dlopen(argv[1],2); // RTLD_NOW
    if (!h) { dprintf(1,"DLOPEN_ERROR %s\n",dlerror()); _exit(2); }
    if (!dlsym(h,argv[2])) { dprintf(1,"SYMBOL_ERROR %s\n",dlerror()); _exit(3); }
#ifdef CHECK_HMI
    struct addr { const char *file; void *base; const char *symbol; void *address; };
    extern int dladdr(const void *,struct addr *);
    if (argv[2][0]=='B') {
        struct bt { unsigned long size; void *init,*op,*cleanup; };
        struct bt *b=dlsym(h,argv[2]);
        struct addr x,y;
        int ok=dladdr(b,&x) && dladdr(b->init,&y) && x.base==y.base && dladdr(b->op,&y) && x.base==y.base && dladdr(b->cleanup,&y) && x.base==y.base;
        dprintf(1,"BT size=%lu in-module callbacks=%d\n",b->size,ok);
        if (!ok) _exit(4);
    }
    if (argv[2][0]=='H' && argv[2][1]=='M' && argv[2][2]=='I' && !argv[2][3]) {
        struct prefix { unsigned tag, versions; void *id,*name,*author,*methods; };
        struct addr a,b;
        struct prefix *m=dlsym(h,argv[2]);
        int id=dladdr(m,&a) && dladdr(m->id,&b) && a.base==b.base;
        int methods=dladdr(m,&a) && dladdr(m->methods,&b) && a.base==b.base;
        dprintf(1,"HMI in-module id=%d methods=%d\n",id,methods);
        if (!id || !methods) _exit(4);
    }
#endif
    dprintf(1,"OK dlopen + dlsym %s\n",argv[2]);
    _exit(0);
}

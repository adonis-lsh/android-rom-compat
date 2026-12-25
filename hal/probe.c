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
    dprintf(1,"OK dlopen + dlsym %s\n",argv[2]);
    _exit(0);
}

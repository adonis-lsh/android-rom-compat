// Minimal Android 9 LP64 ABI, only for the single-process QEMU test.
// Layout reference: AOSP hardware/libhardware android-9.0.0_r1.
typedef struct Module Module;
typedef struct Device Device;
typedef struct Alloc Alloc;
typedef struct { int version,nfd,nint,prime,pitch; } Handle;
typedef struct { int (*open)(const Module*,const char*,Device**); } Methods;
struct Module {
 U tag; H version,hal;
 const char *id,*name,*author;
 Methods *methods; void *dso; L pad[25];
};
struct Device {
 U tag,version; Module *module; L pad[12]; int (*close)(Device*);
};
struct Alloc {
 Device base;
 int (*alloc)(Alloc*,int,int,int,int,const Handle**,int*);
 int (*release)(Alloc*,const Handle*);
 void *unused[8];
};
typedef struct Gralloc Gralloc;
struct Gralloc {
 Module base;
 void *reg,*unreg;
 int (*lock)(const Gralloc*,const Handle*,int,int,int,int,int,void**);
 int (*unlock)(const Gralloc*,const Handle*);
 void *unused[8];
};
#if __SIZEOF_POINTER__ == 8
_Static_assert(sizeof(Module)==248 && sizeof(Device)==120,"LP64");
#else
_Static_assert(sizeof(Module)==128 && sizeof(Device)==64,"ARM32");
#endif
extern int hw_get_module(const char*,const Module**);

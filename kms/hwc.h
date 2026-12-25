// AOSP android-9.0.0_r1 hardware/libhardware/include/hardware/hwcomposer2.h
typedef struct Hwc Hwc;
typedef void (*Fn)(void);
struct Hwc {Device common; void (*caps)(Hwc*,U*,int*); Fn (*get)(Hwc*,int);};
typedef struct {L count; const void *rects;} Region;
enum {OK,CONFIG,DISPLAY,LAYER,PARAM,CHANGES,RESOURCES,UNVALIDATED,UNSUPPORTED};
enum {CLIENT=1,DEVICE=2};
enum {ACCEPT=1,CREATE=2,DESTROY=4,GET_CHANGES=8,ATTR=11,PRESENT=20,
      TARGET=23,COMPOSITION=30,VALIDATE=43};

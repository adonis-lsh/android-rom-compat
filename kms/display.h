// HWC2.0 dispatch for one fixed display, all layers sent to client composition.
typedef struct {int left,top,right,bottom;} Rect;
typedef struct {float left,top,right,bottom;} Crop;
typedef struct {unsigned char r,g,b,a;} Color;
static int virtual_create(Hwc*d,U w,U h,int*f,L*id){return RESOURCES;}
static int virtual_destroy(Hwc*d,L id){return DISPLAY;}
static U virtual_count(Hwc*d){return 0;}
static void text_out(U*n,char*b,const char*s,U len){
 if(!b){*n=len;return;}
 if(*n>len)*n=len;
 for(U i=0;i<*n;i++)b[i]=s[i];
}
static void dump(Hwc*d,U*n,char*b){
 static const char s[]="Pie lab: one 800x1280 CLIENT display, two slots, no hardware vsync\n";
 text_out(n,b,s,sizeof s-1);
}
static int name_of(Hwc*d,L id,U*n,char*b){
 if(id)return DISPLAY;
 text_out(n,b,"KMS lab",7);return OK;
}
static int active(Hwc*d,L id,U*cfg){if(id)return DISPLAY;*cfg=0;return OK;}
static int set_active(Hwc*d,L id,U cfg){return id?DISPLAY:cfg?CONFIG:OK;}
static int configs(Hwc*d,L id,U*n,U*list){
 if(id)return DISPLAY;
 if(!list)*n=1;else if(*n){list[0]=0;*n=1;}
 return OK;
}
static int colors(Hwc*d,L id,U*n,int*list){
 if(id)return DISPLAY;
 if(!list)*n=1;else if(*n){list[0]=0;*n=1;}
 return OK;
}
static int support(Hwc*d,L id,U w,U h,int fmt,int ds){
 if(id)return DISPLAY;
#ifdef LAB_PANEL
 return w==PANEL_W && h==PANEL_H && (fmt==1||fmt==2||fmt==5)?OK:UNSUPPORTED;
#else
 return w==800 && h==1280 && fmt==5 && !ds?OK:UNSUPPORTED;
#endif
}
static int requests(Hwc*d,L id,int*mask,U*n,L*layers,int*req){
 if(id)return DISPLAY;
 if(!valid)return UNVALIDATED;
 *mask=0;*n=0;return OK;
}
static int physical(Hwc*d,L id,int*t){if(id)return DISPLAY;*t=1;return OK;}
static int doze(Hwc*d,L id,int*t){if(id)return DISPLAY;*t=0;return OK;}
static int hdr(Hwc*d,L id,U*n,int*t,float*max,float*avg,float*min){
 if(id)return DISPLAY;
 *n=0;*max=*avg=*min=0;return OK;
}
static int releases(Hwc*d,L id,U*n,L*layers,int*fds){if(id)return DISPLAY;*n=0;return OK;}
static int callback(Hwc*d,int type,void*data,Fn fn){
 if(type<1||type>3)return PARAM;
 if(type==1 && fn)((void(*)(void*,L,int))fn)(data,0,1);
 return OK;
}
static int color_mode(Hwc*d,L id,int mode){return id?DISPLAY:mode?UNSUPPORTED:OK;}
static int transform(Hwc*d,L id,const float*matrix,int hint){return id?DISPLAY:hint?UNSUPPORTED:OK;}
static int power(Hwc*d,L id,int mode){return id?DISPLAY:mode==2?OK:UNSUPPORTED;}
static int vsync(Hwc*d,L id,int mode){return id?DISPLAY:mode==2?OK:UNSUPPORTED;}
static int output(Hwc*d,L id,const Handle*h,int fence){return DISPLAY;}
static int state(L id,L layer){
 if(id)return DISPLAY;
 if(!layer||layer>sizeof(types)/sizeof(types[0])||!types[layer-1])return LAYER;
 return OK;
}
// Geometry and blending are applied by the client, never by a hardware overlay.
#define CLIENT_FIELD(fn,T) static int fn(Hwc*d,L id,L layer,T value){return state(id,layer);}
CLIENT_FIELD(integer_field,int)
CLIENT_FIELD(solid,Color)
CLIENT_FIELD(rectangle,Rect)
CLIENT_FIELD(alpha,float)
CLIENT_FIELD(crop,Crop)
CLIENT_FIELD(region,Region)
CLIENT_FIELD(zorder,U)
static int cursor(Hwc*d,L id,L layer,int x,int y){int e=state(id,layer);return e?e:PARAM;}
static int buffer(Hwc*d,L id,L layer,const Handle*h,int fence){return state(id,layer);}
static Fn display_fn(int key){
 switch(key){
 case 3:return (Fn)virtual_create;
 case 5:return (Fn)virtual_destroy;
 case 6:return (Fn)dump;
 case 7:return (Fn)active;
 case 9:return (Fn)support;
 case 10:return (Fn)colors;
 case 12:return (Fn)configs;
 case 13:return (Fn)name_of;
 case 14:return (Fn)requests;
 case 15:return (Fn)physical;
 case 16:return (Fn)doze;
 case 17:return (Fn)hdr;
 case 18:return (Fn)virtual_count;
 case 19:return (Fn)releases;
 case 21:return (Fn)callback;
 case 22:return (Fn)set_active;
 case 24:return (Fn)color_mode;
 case 25:return (Fn)transform;
 case 26:return (Fn)cursor;
 case 27:case 31:case 37:return (Fn)integer_field;
 case 28:return (Fn)buffer;
 case 29:return (Fn)solid;
 case 32:return (Fn)rectangle;
 case 33:return (Fn)alpha;
 case 35:return (Fn)crop;
 case 36:case 38:return (Fn)region;
 case 39:return (Fn)zorder;
 case 40:return (Fn)output;
 case 41:return (Fn)power;
 case 42:return (Fn)vsync;
 default:return 0;
 }
}

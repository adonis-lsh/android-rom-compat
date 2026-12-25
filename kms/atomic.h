extern int strcmp(const char*,const char*);
typedef struct {U count,*ids; L *values;} Props;
typedef struct {U id,flags; char name[32];} Prop;
typedef struct {U count,*ids;} Planes;
extern Planes *drmModeGetPlaneResources(int);
extern Props *drmModeObjectGetProperties(int,U,U);
extern Prop *drmModeGetProperty(int,U);
extern void *drmModeAtomicAlloc(void);
extern int drmModeAtomicAddProperty(void*,U,U,L),drmModeAtomicCommit(int,void*,U,void*);
extern void drmModeAtomicFree(void*);
extern void drmModeFreeObjectProperties(Props*),drmModeFreeProperty(Prop*),drmModeFreePlaneResources(Planes*);
static U property(U obj,U type,const char *name,L *value){
 Props *ps=drmModeObjectGetProperties(fd,obj,type);
 CHECK(ps);
 U result=0;
 for(U j=0;j<ps->count;j++){
  Prop *p=drmModeGetProperty(fd,ps->ids[j]);
  CHECK(p);
  if(!strcmp(name,p->name)){
   if(value)*value=ps->values[j];
   result=p->id;
  }
  drmModeFreeProperty(p);
  if(result)break;
 }
 drmModeFreeObjectProperties(ps);
 return result;
}

// Single-property listener for the isolated Pie guest's legacy property protocol.
extern int socket(int,int,int),bind(int,const void*,unsigned),listen(int,int),accept(int,void*,void*);
extern int __system_property_area_init(void),__system_property_add(const char*,unsigned,const char*,unsigned);
extern int strcmp(const char*,const char*),dprintf(int,const char*,...),close(int);
extern long recv(int,void*,unsigned long,int);
extern void _exit(int) __attribute__((noreturn));
void _start(void){
 struct {unsigned short family; char path[108];} addr={1,"/dev/socket/property_service"};
 int rc=__system_property_area_init();
 dprintf(1,"PROP area init=%d\n",rc);
 if(rc)_exit(1);
 int fd=socket(1,1,0);
 if(fd<0||bind(fd,&addr,sizeof addr)||listen(fd,4))_exit(2);
 for(;;){
  int c=accept(fd,0,0);
  if(c<0)_exit(3);
  struct {unsigned cmd;char key[32],value[92];} msg;
  if(recv(c,&msg,sizeof msg,256)==sizeof msg && msg.cmd==1){
   msg.key[31]=msg.value[91]=0;
   if(!strcmp(msg.key,"hwservicemanager.ready") && !strcmp(msg.value,"true")){
    rc=__system_property_add(msg.key,sizeof("hwservicemanager.ready")-1,msg.value,4);
    dprintf(1,"PROP %s=%s add=%d\n",msg.key,msg.value,rc);
   }else dprintf(1,"PROP unsupported %s\n",msg.key);
  }
  close(c);
 }
}

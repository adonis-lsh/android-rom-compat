// Isolated guest datagram sink for the Android 9 binary log protocol.
extern int socket(int,int,int),bind(int,const void*,unsigned),dprintf(int,const char*,...);
extern long read(int,void*,unsigned long);
extern void _exit(int) __attribute__((noreturn));
void _start(void){
 struct {unsigned short family; char path[108];} addr={1,"/dev/socket/logdw"};
 int fd=socket(1,2,0);
 if(fd<0||bind(fd,&addr,sizeof addr))_exit(2);
 dprintf(1,"LOG sink ready\n");
 char buf[8194];
 for(;;){
  long n=read(fd,buf,8192);
  if(n<=0)_exit(3);
  if(n<14 || buf[0]==2 || buf[0]==5)continue;
  buf[n]=buf[n+1]=0;
  // log_id (1), tid (2), sec/nsec (8), priority (1), tag, text.
  char *tag=buf+12,*msg=tag;
  while(*msg)msg++;
  dprintf(1,"LOG %u %s: %s\n",(unsigned char)buf[11],tag,msg+1);
 }
}

// Single-touch virtual peripheral for the isolated QEMU board.
// Protocol: one T plus two little-endian uint16 coordinates. No key or shell protocol.
typedef unsigned short U16;
typedef unsigned char U8;
struct event {long sec,usec;U16 type,code;int value;};
struct device {char name[80];U16 bus,vendor,product,version;int ff,max[64],min[64],fuzz[64],flat[64];};
static struct device dev={.name="Lab QEMU panel",.bus=6,.vendor=1,.product=1,.version=1,.max={[0]=PANEL_W-1,[1]=PANEL_H-1}};
extern int open(const char*,int,...),ioctl(int,unsigned,...),usleep(unsigned);
extern long read(int,void*,unsigned long),write(int,const void*,unsigned long);
extern void _exit(int) __attribute__((noreturn));
static void send(int fd, U16 type,U16 code,int value){
 struct event e={0,0,type,code,value};
 if(write(fd,&e,sizeof e)!=sizeof e)_exit(6);
}
void _start(void){
 int wire=open("/dev/vport4p2",2);
 if(wire<0)_exit(1);
 int fd=open("/dev/uinput",1);
 if(fd<0)_exit(2);
 // Linux uinput.h, 4.4: EV_KEY, EV_ABS, BTN_TOUCH, ABS_X/Y, INPUT_PROP_DIRECT.
 if(ioctl(fd,0x40045564,1)||ioctl(fd,0x40045564,3)||ioctl(fd,0x40045565,330)||
    ioctl(fd,0x40045567,0)||ioctl(fd,0x40045567,1)||ioctl(fd,0x4004556e,1))_exit(3);
 if(write(fd,&dev,sizeof dev)!=sizeof dev||ioctl(fd,0x5501,0))_exit(4);
 write(wire,"READY\n",6);
 for(;;){
  U8 cmd[5];int n=0;
  while(n<5){long k=read(wire,cmd+n,5-n);if(k<=0)_exit(5);n+=k;}
  int x=cmd[1]+256*cmd[2],y=cmd[3]+256*cmd[4];
  if(cmd[0]!='T'||x>=PANEL_W||y>=PANEL_H)_exit(7);
  send(fd,1,330,1);send(fd,3,0,x);send(fd,3,1,y);send(fd,0,0,0);
  usleep(90000);
  send(fd,1,330,0);send(fd,0,0,0);
  write(wire,"UP\n",3);
  usleep(500000);
 }
}

// CPU client composition test: a stationary dusk landscape and a moving light.
static U dusk[1280][800];
static U blend(U a,U b,int t){
 U rb=(((a&0xff00ff)*(256-t)+(b&0xff00ff)*t)>>8)&0xff00ff;
 U g=(((a&0xff00)*(256-t)+(b&0xff00)*t)>>8)&0xff00;
 return rb|g;
}
static int tri(int v,int period){
 int z=v%period;
 return z<=period/2?z:period-z;
}
static void scene(void *ptr,U pitch,U frame){
 if(frame==1)for(int y=0;y<1280;y++){
  U sky=y<440?blend(0x191944,0xb05d92,y*256/440):
        y<800?blend(0xb05d92,0xffb37d,(y-440)*256/360):
              blend(0x995784,0x101d40,(y-800)*256/480);
  for(int x=0;x<800;x++){
   U color=sky;
   if(y<400 && (x*859+y*239+13*x*y)%2711==0)color=0xffe2c5;
   if(y<800){
    if(y>565+tri(x+73,624)/2+tri(x+7,173)/2)color=0xa75279;
    if(y>653+tri(x+205,432)/2+tri(x,89)/2)color=0x713d70;
    if(y>728+tri(x+11,853)/3)color=0x402b58;
   }else if(y%11==0)color=blend(color,0xffb37d,35);
   if(y>934+tri(x+136,1200)*2/3+tri(x+58,209)/3)color=0x201e42;
   if(y>1040+tri(x+73,816)/2)color=0x111831;
   dusk[y][x]=color;
  }
 }
 int cx=180+frame*3;
 for(int y=0;y<1280;y++){
  U *row=(U*)((char*)ptr+y*pitch);
  for(int x=0;x<800;x++){
   int dx=x-cx,dy=y-434,r2=dx*dx+dy*dy;
   U rgb=dusk[y][x];
   if(r2<270*270)rgb=blend(rgb,0xffb268,100-r2/729);
   if(r2<136*136)rgb=blend(0xfff4c5,0xff996b,(y-298)*256/272);
   if(y>=800 && y<1130 && y%7<2 && dx*dx<1600+tri(y*61,179)*115)
    rgb=blend(rgb,0xffcc85,(1130-y)*2/3);
   row[x]=rgb|0xff000000;
  }
 }
}

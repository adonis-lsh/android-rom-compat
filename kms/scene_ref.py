# Independent vector reference for the guest's CPU-composed client target.
import numpy as np
Y,X=np.ogrid[:1280,:800]
def tri(x,p):return np.minimum(x%p,(-x)%p)
def rgb(n):return np.array([n>>16,n>>8&255,n&255])
def mix(a,b,t):
    w=t[...,None]
    return (a*(256-w)+b*w)//256
def reference(i):
    y,x=Y,X
    a=np.empty((1280,800,3),dtype=np.int32)
    a[:440]=mix(rgb(0x191944),rgb(0xb05d92),y[:440]*256//440)
    a[440:800]=mix(rgb(0xb05d92),rgb(0xffb37d),y[:360]*256//360)
    a[800:]=mix(rgb(0x995784),rgb(0x101d40),y[:480]*256//480)
    a[(y<400)&((x*859+y*239+13*x*y)%2711==0)]=rgb(0xffe2c5)
    for line,c in [(565+tri(x+73,624)//2+tri(x+7,173)//2,0xa75279),(653+tri(x+205,432)//2+tri(x,89)//2,0x713d70),(728+tri(x+11,853)//3,0x402b58)]:
        a[(y<800)&(y>line)]=rgb(c)
    a[803::11]=(a[803::11]*221+rgb(0xffb37d)*35)//256
    a[y>934+tri(x+136,1200)*2//3+tri(x+58,209)//3]=rgb(0x201e42)
    a[y>1040+tri(x+73,816)//2]=rgb(0x111831)
    dx=x-180-3*i
    r=dx**2+(y-434)**2
    for mask,col,t in [(r<270**2,0xffb268,100-r//729),(r<136**2,0xff996b,(y-298)*256//272),((y>=800)&(y<1130)&(y%7<2)&(dx**2<1600+tri(y*61,179)*115),0xffcc85,(1130-y)*2//3)]:
        if col==0xff996b:a[mask]=rgb(0xfff4c5)
        a[mask]=mix(a[mask],rgb(col),np.broadcast_to(t,r.shape)[mask])
    return a.astype('uint8').tobytes()

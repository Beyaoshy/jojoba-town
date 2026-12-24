from PIL import Image
H=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))+(255,)
C=dict(cap=H('b98a5a'),capd=H('946a40'),capl=H('d9b07e'),brim=H('e3c094'),hair=H('2a1d1a'),hairl=H('46322a'),
 sk=H('dba272'),skd=H('bf8357'),skl=H('ecb98b'),ch=H('e08a72'),w=H('ffffff'),k=H('1b1420'),br=H('5b3420'),mo=H('8c3f35'),
 km=H('f7f1e4'),kmd=H('d5cab8'),v=H('0f6b4a'),vd=H('0a4a35'),vl=H('1b8c62'),g=H('f6c945'),gd=H('c8932a'),
 r=H('c22b3a'),rd=H('8f1c30'),ind=H('26326b'),shoe=H('b5651d'),shl=H('f0b64a'),cup=H('fdfdfd'),cupd=H('c9d6ea'),tea=H('b8713a'),
 st=H('ffffff')[:3]+(150,),f1=H('1ea7a0'),f2=H('2f5fd0'))
class S:
    def __init__(s): s.i=Image.new('RGBA',(32,32)); s.p=s.i.load()
    def r(s,x0,y0,x1,y1,c):
        c=C.get(c,c)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                if 0<=x<32 and 0<=y<32: s.p[x,y]=c
    def d(s,pts,c):
        for x,y in pts: s.r(x,y,x,y,c)
def outline(im,col=(38,22,32,255)):
    o=im.copy();q=o.load();p=im.load()
    for y in range(32):
        for x in range(32):
            if p[x,y][3]==0 and any(0<=x+a<32 and 0<=y+b<32 and p[x+a,y+b][3]==255 for a,b in((1,0),(-1,0),(0,1),(0,-1))): q[x,y]=col
    return o
def ajrak(s,x0,y0,x1,y1):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            m=(x+y)%4; s.r(x,y,x,y,'r' if m in(0,2) else 'ind' if m==1 else 'rd')
            if (x-x0)%3==1 and (y-y0)%3==1: s.r(x,y,x,y,'km')
def legs(s,f,b):
    for n,(x0,x1) in enumerate(((11,14),(17,20))):
        up=2 if (f==0 and n==0) or (f==2 and n==1) else 0
        s.r(x0,26,x1,28-up,'kmd'); s.r(x0,26,x0+1,28-up,'km')
        s.r(x0,29-up,x1,30-up,'shoe'); s.r(x0+1,29-up,x1-1,29-up,'shl')
def front(f):
    s=S(); b=0 if f==1 else 1; legs(s,f,b)
    # kameez, waistcoat
    s.r(10,17+b,21,26,'km'); s.r(10,26,21,26,'g'); s.d([(12,25),(19,25)],'kmd')
    s.r(11,17+b,20,23,'v'); s.r(11,23,20,23,'vd'); s.r(15,17+b,16,23,'km')
    s.r(14,17+b,14,23,'g'); s.r(17,17+b,17,23,'g'); s.d([(12,20),(12,22),(19,20)],'g'); s.d([(15,19),(15,21)],'gd')
    sw=1 if f==0 else 0; sw2=1 if f==2 else 0
    s.r(8,18+b,9,22-sw,'km'); s.r(8,23-sw,9,23-sw,'sk'); s.r(22,18+b,23,22-sw2,'kmd'); s.r(22,23-sw2,23,23-sw2,'skd')
    ajrak(s,18,17+b,21,24); s.r(18,25,21,25,'g'); s.r(9,17+b,22,17+b,'r'); s.d([(11,17+b),(14,17+b),(17,17+b),(20,17+b)],'g')
    # chai
    y=21-sw; s.r(5,y,8,y+2,'cup'); s.r(5,y,8,y,'tea'); s.r(5,y+2,8,y+2,'cupd'); 
    # head
    s.r(9,8+b,22,14+b,'sk'); s.r(10,15+b,21,15+b,'sk'); s.r(11,16+b,20,16+b,'skd'); s.r(8,11+b,8,13+b,'sk'); s.r(23,11+b,23,13+b,'skd')
    s.r(9,8+b,22,8+b,'hair'); s.r(9,9+b,9,11+b,'hair'); s.r(22,9+b,22,11+b,'hair'); s.r(10,9+b,11,9+b,'hair'); s.r(20,9+b,21,9+b,'hair')
    for x in(12,18):
        s.r(x,10+b,x+1,10+b,'hair'); s.r(x,11+b,x+1,13+b,'w'); 
    s.r(13,11+b,13,13+b,'br'); s.r(18,11+b,18,13+b,'br'); s.d([(13,12+b),(18,12+b)],'k')
    s.r(10,14+b,11,14+b,'ch'); s.r(20,14+b,21,14+b,'ch'); s.r(15,13+b,16,13+b,'skd'); s.r(14,15+b,17,15+b,'mo'); s.r(15,15+b,16,15+b,'w'); s.d([(13,14+b),(18,14+b)],'mo')
    s.r(11,3+b,20,3+b,'capl'); s.r(10,4+b,21,5+b,'cap'); s.r(8,6+b,23,7+b,'brim'); s.r(8,7+b,23,7+b,'capd'); s.r(9,6+b,12,6+b,'capl')
    s.d([(21,4+b),(22,3+b),(22,2+b),(23,1+b)],'f1'); s.d([(23,2+b),(23,3+b)],'f2'); s.d([(22,5+b)],'g')
    im=outline(s.i); q=im.load()
    for x,yy in(((6,18),(7,17)) if f!=2 else ((7,18),(6,17))): 
        if q[x,yy-sw][3]==0: q[x,yy-sw]=C['st']
    return im
def back(f):
    s=S(); b=0 if f==1 else 1; legs(s,f,b)
    s.r(10,17+b,21,26,'km'); s.r(10,26,21,26,'g')
    sw=1 if f==2 else 0; sw2=1 if f==0 else 0
    s.r(8,18+b,9,22-sw,'km'); s.r(8,23-sw,9,23-sw,'sk'); s.r(22,18+b,23,22-sw2,'kmd'); s.r(22,23-sw2,23,23-sw2,'skd')
    ajrak(s,10,17+b,21,23); s.r(10,24,21,24,'g'); s.d([(11,25),(14,25),(17,25),(20,25)],'r')
    s.r(9,8+b,22,14+b,'hair'); s.r(10,15+b,21,15+b,'hair'); s.r(12,16+b,19,16+b,'skd'); s.r(8,11+b,8,13+b,'sk'); s.r(23,11+b,23,13+b,'skd'); s.r(11,9+b,16,10+b,'hairl')
    s.r(11,3+b,20,3+b,'capl'); s.r(10,4+b,21,5+b,'cap'); s.r(8,6+b,23,7+b,'brim'); s.r(8,7+b,23,7+b,'capd')
    s.d([(10,4+b),(9,3+b),(9,2+b),(8,1+b)],'f1'); s.d([(8,2+b),(8,3+b)],'f2')
    return outline(s.i)
def left(f):
    s=S(); b=0 if f==1 else 1
    if f==1: L=[(13,17,0)]
    elif f==0: L=[(16,19,1),(10,13,0)]
    else: L=[(10,13,1),(16,19,0)]
    for x0,x1,u in L:
        s.r(x0,26,x1,28-u,'kmd'); s.r(x0,26,x0+1,28-u,'km'); s.r(x0-1,29-u,x1,30-u,'shoe'); s.r(x0,29-u,x1-1,29-u,'shl')
    s.r(11,17+b,20,26,'km'); s.r(11,26,20,26,'g'); s.r(18,24,20,25,'kmd')
    s.r(11,17+b,20,23,'v'); s.r(11,17+b,11,23,'g'); s.r(12,23,20,23,'vd')
    ajrak(s,15,17+b,20,22); s.r(15,23,20,23,'g'); s.r(11,17+b,20,17+b,'r')
    dx={0:-1,1:0,2:1}[f]
    s.r(13+dx,19+b,15+dx,21,'km'); s.r(10+dx,21,14+dx,22,'km'); s.r(9+dx,21,10+dx,22,'sk')
    s.r(6+dx,19,8+dx,22,'cup'); s.r(6+dx,19,8+dx,19,'tea'); s.r(6+dx,22,8+dx,22,'cupd')
    s.r(9,8+b,22,14+b,'sk'); s.r(10,15+b,20,15+b,'sk'); s.r(11,16+b,19,16+b,'skd')
    s.r(16,8+b,22,13+b,'hair'); s.r(17,14+b,21,15+b,'hair'); s.r(9,8+b,22,8+b,'hair'); s.r(15,9+b,15,10+b,'hair'); s.r(18,9+b,21,9+b,'hairl')
    s.r(16,11+b,17,13+b,'sk'); s.r(17,12+b,17,12+b,'skd'); s.r(8,13+b,8,13+b,'sk')
    s.r(10,10+b,12,10+b,'hair'); s.r(10,11+b,12,13+b,'w'); s.r(10,11+b,11,13+b,'br'); s.r(10,12+b,10,12+b,'k'); s.r(12,14+b,13,14+b,'ch'); s.r(9,15+b,11,15+b,'mo')
    s.r(11,3+b,19,3+b,'capl'); s.r(10,4+b,21,5+b,'cap'); s.r(8,6+b,23,7+b,'brim'); s.r(8,7+b,23,7+b,'capd'); s.r(9,6+b,12,6+b,'capl')
    s.d([(17,4+b),(18,3+b),(19,2+b),(20,1+b)],'f1'); s.d([(19,3+b),(20,2+b)],'f2'); s.d([(17,5+b)],'g')
    im=outline(s.i);q=im.load()
    for x,y in((7+dx,16),(6+dx,15)) if f!=2 else ((6+dx,16),(7+dx,15)):
        if q[x,y][3]==0:q[x,y]=C['st']
    return im
def sheet(fr,lf,bk,fn):
    o=Image.new('RGBA',(96,128))
    for f in range(3):
        l=lf(f)
        for r,im in enumerate((fr(f),l,l.transpose(Image.FLIP_LEFT_RIGHT),bk(f))): o.paste(im,(f*32,r*32))
    o.save(fn); return o
# ---- markhor
C.update(mf=H('cfa57a'),mfd=H('a67c55'),mfl=H('e9cba6'),hn=H('6b4a36'),hnl=H('a98260'),hoof=H('3a2a28'),bd=H('f3e6d2'),no=H('4a2f2a'))
def horn(s,x,y,dx,n):
    for i in range(n):
        a=x+dx*(i//2)+(1 if i%4==1 else 0)*dx; s.r(min(a,a+1),y-i,max(a,a+1),y-i,'hnl' if i%2 else 'hn')
def mfront(f,bk=False):
    s=S(); b=0 if f==1 else 1
    for n,(a,c) in enumerate(((11,13),(18,20))):
        u=1 if (f==0 and n==0) or (f==2 and n==1) else 0
        s.r(a,25,c,28-u,'mfd'); s.r(a,29-u,c,29-u,'hoof')
    s.r(10,19+b,21,26,'mf'); s.r(12,21,19,26,'mfl')
    horn(s,12,12+b,-1,10); horn(s,18,12+b,1,10)
    s.r(8,14+b,10,15+b,'mfd'); s.r(21,14+b,23,15+b,'mfd')
    s.r(11,12+b,20,18+b,'mf'); s.r(12,19+b,19,20+b,'mfl')
    if bk:
        s.r(12,13+b,19,17+b,'mfd'); s.r(12,21,19,26,'mf'); s.r(14,21,17,24,'bd'); s.r(11,20,20,20,'r')
    else:
        s.r(15,12+b,16,16+b,'mfl'); s.r(12,14+b,13,15+b,'k'); s.r(18,14+b,19,15+b,'k'); s.d([(12,14+b),(18,14+b)],'w')
        s.r(14,18+b,17,19+b,'no'); s.r(11,21,20,22,'r'); s.d([(12,21),(15,22),(18,21)],'g'); s.r(14,21+b,17,24,'bd'); s.r(15,25,16,25,'bd'); 
    return outline(s.i)
def mleft(f):
    s=S(); b=0 if f==1 else 1
    o={0:(-1,1),1:(0,0),2:(1,-1)}[f]
    for i,x in enumerate((12,15,21,24)):
        e=o[i%2]; s.r(x+e,24,x+e+1,28,'mfd' if i%2 else 'mf'); s.r(x+e,29,x+e+1,29,'hoof')
    s.r(12,18+b,26,24,'mf'); s.r(13,23,25,24,'mfl'); s.r(14,18+b,25,18+b,'mfd'); s.r(27,17+b,28,19+b,'mfd')
    s.r(16,18+b,23,21,'r'); s.r(16,21,23,21,'g'); s.d([(17,19+b),(20,19+b),(23,19+b)],'g'); s.d([(18,20+b),(21,20+b)],'ind')
    s.r(10,14+b,14,21,'mf'); s.r(10,20,14,21,'r'); s.d([(11,20),(13,20)],'g'); s.r(9,18+b,11,23,'bd')
    for i in range(11):
        a=11+i//2+(1 if i%4==1 else 0); s.r(a,11+b-i,a+1,11+b-i,'hnl' if i%2 else 'hn')
    s.r(8,12+b,13,16+b,'mf'); s.r(5,14+b,9,17+b,'mfl'); s.r(5,15+b,5,16+b,'no'); s.r(8,13+b,9,14+b,'k'); s.d([(8,13+b)],'w'); s.r(14,13+b,16,14+b,'mfd'); s.r(6,18+b,8,19+b,'bd')
    return outline(s.i)
a=sheet(front,left,back,'eshan-host.png'); m=sheet(mfront,mleft,lambda f:mfront(f,True),'markhor.png')
p=Image.new('RGBA',(2*96+12,128),(214,226,246,255)); p.alpha_composite(a,(0,0)); p.alpha_composite(m,(108,0)); p.resize((p.width*6,p.height*6),0).save('prev.png')

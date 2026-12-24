import json,random,math,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
random.seed(24);rng=np.random.default_rng(24)
S='christmas-getaway/tilesets/'
L=lambda n:Image.open(S+n+'.png').convert('RGBA')
cs=L('withjulio/christmas-tileset');wt=L('withjulio/winter-terrain');an=L('withjulio/animals')
rb=L('WA_Room_Builder');tb=L('WA_Tables');se=L('WA_Seats');of=L('WA_Other_Furniture');de=L('WA_Decoration');mi=L('WA_Miscellaneous')
T=32;W,H=100,110
def t(sheet,c,r,w=1,h=1,trim=False):
    i=sheet.crop((int(c*T),int(r*T),int((c+w)*T),int((r+h)*T)))
    return i.crop(i.getbbox()) if trim else i
def D(x0,y0,x1,y1): # coords as seen in the 1932px preview of the christmas sheet
    k=2400/1932*(2/3);k=1600/1932
    i=cs.crop((int(x0*k),int(y0*k),int(x1*k),int(y1*k)));return i.crop(i.getbbox())
ground=Image.new('RGBA',(W*T,H*T));above=Image.new('RGBA',(W*T,H*T))
coll=np.zeros((H,W),bool);busy=np.zeros((H,W),bool);roofs={};anims=[]
# ---------- noise ----------
def noise(cell,seed):
    r=np.random.default_rng(seed);g=r.random((H*T//cell+3,W*T//cell+3)).astype('f4')
    return np.asarray(Image.fromarray(g).resize((g.shape[1]*cell,g.shape[0]*cell),Image.BICUBIC))[:H*T,:W*T]
N=noise(96,1)*.6+noise(32,2)*.28+noise(8,3)*.12
NC=noise(128,1)*.72+noise(48,2)*.24+noise(8,3)*.04
F=noise(8,5)
yy,xx=np.mgrid[0:H*T,0:W*T].astype('f4');xx/=T;yy/=T
def tex(tiles,seed=0,weights=None):
    r=random.Random(seed);im=Image.new('RGBA',(W*T,H*T))
    for j in range(H):
        for i in range(W): im.paste(r.choices(tiles,weights)[0],(i*T,j*T))
    return np.asarray(im).copy()
def rrect(x0,y0,x1,y1,r): # signed distance, <0 inside
    qx=np.abs(xx-(x0+x1)/2)-(x1-x0)/2+r;qy=np.abs(yy-(y0+y1)/2)-(y1-y0)/2+r
    return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
def shift(m,dy,dx=0): 
    o=np.zeros_like(m);h,w=m.shape
    o[max(dy,0):h+min(dy,0),max(dx,0):w+min(dx,0)]=m[max(-dy,0):h-max(dy,0),max(-dx,0):w-max(dx,0)];return o
def edge(m,n=2):
    e=m.copy()
    for k in range(1,n+1):
        for d in((k,0),(-k,0),(0,k),(0,-k)): e&=shift(m,*d)
    return m&~e
# ---------- water ----------
G=tex([t(cs,12,32),t(cs,13,32),t(cs,14,32),t(cs,12,33),t(cs,13,33)],1,[8,1,1,1,1])
dist=rrect(14,13,86,88,12)+(NC-.5)*6
deep=dist>7+(noise(64,9)-.5)*6
DP=tex([t(cs,20,27),t(cs,21,27),t(cs,22,27)],2,[6,1,1]);G[deep]=DP[deep]
G[edge(deep,3)]=(98,136,245,255)
isl=dist<0
# little islets
for (ix,iy,ir) in((7,30,3.2),(93,50,3.4),(7,70,3),(92,20,2.8),(28,100,3),(76,101,3.2),(93,78,3)):
    isl|=(np.hypot(xx-ix,(yy-iy)*1.15)+(N-.5)*3)<ir
# cliffs
CL=np.asarray(t(cs,2,34,1,3)).copy();ct=np.tile(CL,(H//3+1,W,1))[:H*T,:W*T]
cl=np.zeros_like(isl)
for d in range(1,58): cl|=shift(isl,d)
cl&=~isl
foam=np.zeros_like(isl)
for d in range(1,8): foam|=shift(cl|isl,d)|shift(cl|isl,0,d)|shift(cl|isl,0,-d)
foam&=~(cl|isl);G[foam]=(78,120,228,255)
G[cl]=ct[cl]
low=cl&~shift(cl,-6);G[low]=(190,222,255,255);lo2=cl&~shift(cl,-2);G[lo2]=(66,92,190,255)
# land: ice and snow
ICE=tex([t(wt,12,0),t(wt,13,0),t(wt,14,0),t(wt,12,1),t(wt,13,1),t(wt,14,1)],3)
SN=tex([t(wt,c,r) for r in(0,1) for c in range(8)]+[t(wt,c,3) for c in range(8)]+[t(wt,c,4) for c in range(8)]+[t(wt,1,2),t(wt,2,2),t(wt,3,2)],4,[4]*16+[1]*16+[.5]*3)
G[isl]=SN[isl]
lake=rrect(66,53,81,62,4.4)+(N-.5)*2.4<0
icep=((N>.60)&(dist<-1.5))&~lake
G[icep]=ICE[icep];G[edge(icep,2)]=(176,206,246,255)
G[lake]=ICE[lake];G[edge(lake,5)]=(120,178,244,255);G[edge(lake,2)]=(86,120,206,255)
rim=edge(isl,5);G[rim]=(226,240,255,255);G[edge(isl,2)]=(112,150,226,255)
# ---------- alps ----------
def alps(G):
    h=int(13.6*T);X=np.arange(W*T)/T
    def ridge(seed,peaks,base):
        q=np.random.default_rng(seed);y=np.full(W*T,base,'f4')
        for(px,py,sl) in peaks: y=np.minimum(y,py+np.abs(X-px)*sl)
        return y+np.interp(X,np.arange(0,W+1,.5),q.normal(0,.22,len(np.arange(0,W+1,.5))))
    lay=[(41,[(4,4.6,.62),(17,2.2,.6),(31,3.6,.7),(44,1.2,.62),(58,3.2,.66),(71,1.6,.6),(84,3.8,.66),(97,2.6,.62)],13,(150,176,226),(196,216,248)),
         (42,[(-2,6,.6),(10,5.2,.72),(24,6.6,.7),(37,5.4,.74),(51,6.4,.72),(64,5.2,.74),(78,6.4,.7),(91,5.0,.72),(101,6.6,.7)],13.6,(104,122,170),(228,240,255))]
    yr=np.arange(h)[:,None]/T
    for sd,pk,ba,rock,snow in lay:
        y=ridge(sd,pk,ba);m=(yr>=y[None])&(yr<13.6)
        n=N[:h];g=np.gradient(np.convolve(y,np.ones(20)/20,'same'))*T
        side=(g[None]+ (noise(32,sd+3)[:h]-.5)*1.2)>0   # right-hand faces in shade
        depth=yr-y[None]
        sn=depth<(2.6+(noise(32,sd)[:h]-.5)*4.2+(noise(8,sd+1)[:h]-.5)*1.6)
        rk=np.array(rock);c=np.where(side[...,None],rk*.8,rk*1.04);sc=np.where(side[...,None],np.array(snow)*np.array([.82,.88,.98]),np.array(snow))
        band=((depth*3+noise(16,sd+5)[:h]*2)%1.6<.16);c=np.where(band[...,None],c*.86,c)
        c=np.where(sn[...,None],sc,c)
        G[:h][m]=np.concatenate([np.clip(c,0,255),np.full(c.shape[:2]+(1,),255)],-1).astype('u1')[m]
        e=m&~shift(m,3);G[:h][e]=(*[int(v*.62) for v in rock],255)
    return G
sky=np.zeros((int(13.6*T),W*T,4),'u1');gr=np.linspace(0,1,sky.shape[0])[:,None]
for q,(a,b) in enumerate(((126,226),(170,236),(232,252))): sky[...,q]=(a+(b-a)*gr).astype('u1')
sky[...,3]=255;keep=G.copy();G[:sky.shape[0]]=sky;G=alps(G);hh=sky.shape[0]
front=(isl|cl);G[:hh][front[:hh]]=keep[:hh][front[:hh]]
# snowy meadow joins the village to the mountains
foot=(yy>12.2+(NC-.5)*2.4)&(yy<24)&(xx>-1)&(xx<101)&~front&(yy<13.8+(1-np.clip(np.minimum(xx,100-xx)/16,0,1))*0+3*np.clip(1-np.abs(xx-50)/52,0,1)+(N-.5)*2)
G[foot]=SN[foot];fe=edge(foot|isl,3)&foot&(yy>13.4);G[fe]=(226,240,255,255)
MEADOW=foot
# ---------- paths ----------
CB0=tex([t(cs,17,29),t(cs,18,29),t(cs,19,29),t(cs,17,30),t(cs,18,30),t(cs,19,30)],5)
CB=CB0.copy();CB[...,:3]=np.clip(CB0[...,:3].astype('f4')*np.array([1.5,1.38,1.25])+16,0,255).astype('u1')
P=np.zeros_like(isl)
WX=(noise(224,31)-.5)*3.4;WY=(noise(224,32)-.5)*3.0
def rr2(x0,y0,x1,y1,r):
    a=xx+WX*np.clip(np.abs(yy-86)/4,0,1)*np.clip(np.abs(yy-24)/5,0,1);b=yy+WY*np.where(np.abs(yy-29)<4,.45,1)
    qx=np.abs(a-(x0+x1)/2)-(x1-x0)/2+r;qy=np.abs(b-(y0+y1)/2)-(y1-y0)/2+r
    return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
def road(x0,y0,x1,y1,r=.6):
    global P;P|=rr2(x0,y0,x1,y1,r)+(F-.5)*.6<0
road(48,24,52,90);road(24,27,76,30);road(24,47,76,50);road(24,63,76,66)
road(24,47,27,66);road(62,49,65,66);road(24,75,76,78);road(24,63,27,78);road(73,63,76,84)
P|=(np.hypot((xx-50)/10.5,(yy-48)/8.6)+(F-.5)*.05)<1
road(30,77,35,82);road(26,29,28.5,29);road(70,25,73,28);road(17,31,26,34)
P&=isl&~lake
sh=shift(P,4)&~P&isl&~lake;G[sh]=(176,196,232,255)
G[P]=CB[P];G[edge(P,2)]=(96,82,70,255)
snowbits=P&(noise(16,11)>.72)&(F>.38);G[snowbits]=(214,230,255,255)
pathT=P.reshape(H,T,W,T).mean((1,3))>.35
ground=Image.fromarray(G.astype('u1'));gd=ImageDraw.Draw(ground)
land=(isl.reshape(H,T,W,T).mean((1,3))>.8);coll|=~land;land0=land;scen=((isl|MEADOW).reshape(H,T,W,T).mean((1,3))>.9)&~land
# ---------- helpers ----------
def shadow(x,y,w,h,a=60):
    s=Image.new('RGBA',(w,h));ImageDraw.Draw(s).ellipse((0,0,w-1,h-1),fill=(40,50,110,a));ground.alpha_composite(s,(int(x),int(y)))
def put(sp,cx,by,base=1,solid=None,split=True,layer=None):
    """sprite centred on tile-x cx, bottom at tile-y by (float). base rows stay under people, rest over them."""
    x=int(cx*T-sp.width/2);y=int(by*T-sp.height);g=layer or ground
    if not split or sp.height<=base*T+6: g.alpha_composite(sp,(x,y))
    else:
        k=sp.height-int(base*T)
        ground.alpha_composite(sp.crop((0,k,sp.width,sp.height)),(x,y+k));above.alpha_composite(sp.crop((0,0,sp.width,k)),(x,y))
    if solid:
        for(a,b,c,d) in [solid]: coll[b:b+d,a:a+c]=True
    j0,j1=max(0,y//T),min(H,int(math.ceil(by)));busy[j0:j1,max(0,x//T):min(W,(x+sp.width)//T+1)]=True
FN=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',11)
def label(txt,z=1,fg=(255,244,214),size=11,outline=(48,26,18)):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
    b=f.getbbox(txt);i=Image.new('L',(b[2]-b[0]+6,b[3]-b[1]+6));ImageDraw.Draw(i).text((3-b[0],3-b[1]),txt,fill=255,font=f)
    m=np.asarray(i)>120;o=np.zeros_like(m)
    for a in(-1,0,1):
        for c in(-1,0,1): o|=shift(m,a,c)
    r=np.zeros(m.shape+(4,),'u1');r[o]=(*outline,255);r[m]=(*fg,255)
    im=Image.fromarray(r);return im.resize((im.width*z,im.height*z),0)
def plank(w,h,base=(124,78,50)):
    i=Image.new('RGBA',(w,h),(*base,255));d=ImageDraw.Draw(i);dk=tuple(int(c*.72) for c in base);lt=tuple(min(255,int(c*1.16)) for c in base)
    for y in range(0,h,10):
        d.line((0,y,w,y),fill=dk);d.line((0,y+1,w,y+1),fill=lt)
        for x in range((y*7)%53,w,61): d.line((x,y,x,y+9),fill=dk)
    d.rectangle((0,0,w-1,h-1),outline=(52,30,22));d.rectangle((1,1,w-2,h-2),outline=dk);return i
def signboard(txt,size=12,z=1,pad=9,snow=True):
    l=label(txt,z,size=size);b=plank(l.width+pad*2,l.height+pad+3);b.alpha_composite(l,(pad,(b.height-l.height)//2+1))
    if snow:
        o=Image.new('RGBA',(b.width,b.height+5));o.alpha_composite(b,(0,5));d=ImageDraw.Draw(o);x=0;r=random.Random(txt)
        while x<b.width: 
            w=r.randint(8,18);d.ellipse((x-3,r.randint(0,2),x+w+3,11),fill=(236,245,255));x+=w
        d.line((0,11,b.width,11),fill=(176,202,240));return o
    return b
def window(w=26,h=26,lit=True):
    i=Image.new('RGBA',(w,h),(58,34,24,255));d=ImageDraw.Draw(i);d.rectangle((3,3,w-4,h-4),fill=(255,214,120) if lit else (120,170,220));d.rectangle((3,3,w-4,9),fill=(255,236,170) if lit else (170,206,240))
    d.line((w//2,3,w//2,h-4),fill=(58,34,24),width=2);d.line((3,h//2,w-4,h//2),fill=(58,34,24),width=2);d.rectangle((0,h-4,w,h),fill=(236,245,255));return i
def brick(w,h):
    i=Image.new('RGBA',(w,h));b=Image.new('RGBA',(32,32),(104,48,46,255));d=ImageDraw.Draw(b)
    for y in range(0,32,8):
        d.line((0,y,32,y),fill=(66,30,34));o=8 if (y//8)%2 else 0
        for x in range(o,33,16): d.line((x,y,x,y+7),fill=(66,30,34))
        d.line((0,y+1,32,y+1),fill=(130,62,56))
    for x in range(0,w,32):
        for y in range(0,h,32): i.paste(b,(x,y))
    return i
def roofart(w,h,seed,tint):
    r=random.Random(seed);i=Image.new('RGBA',(w,h));d=ImageDraw.Draw(i)
    for y in range(0,h,12):
        off=(y//12%2)*9
        for x in range(-off,w,18):
            k=r.uniform(.86,1.1);c=tuple(min(255,int(v*k*(1.08-.25*y/h))) for v in tint)
            d.rectangle((x,y,x+17,y+11),fill=c,outline=tuple(int(v*.55) for v in tint));d.line((x+1,y+1,x+16,y+1),fill=tuple(min(255,int(v*1.25)) for v in c))
    # snow blanket on the top, tongues dripping down, loose patches
    sn=np.zeros((h,w),bool);X=np.arange(w);dep=np.zeros(w)
    for k in range(int(w/46)):
        cx=r.uniform(0,w);a=r.uniform(.2,.42)*h;s=r.uniform(34,64);dep=np.maximum(dep,a*np.clip(1-((X-cx)/s)**2,0,1)**.6)
    dep=np.maximum(dep,h*.17+4*np.sin(X/13+seed));Y=np.arange(h)[:,None];sn=Y<dep[None]
    gy,gx=np.mgrid[0:h,0:w]
    for k in range(int(w*h/9000)):
        cx,cy,a,b=r.uniform(20,w-20),r.uniform(h*.45,h-26),r.uniform(12,34),r.uniform(6,13);sn|=((gx-cx)/a)**2+((gy-cy)/b)**2+.3*np.sin(gx/5+k)<1
    sn[h-9:h-1]|=(np.sin(X/9+seed)+np.sin(X/23))[None]>-.4
    a=np.asarray(i).copy();b=sn&~shift(sn,-3);a[sn]=(232,242,255,255);a[sn&~shift(sn,-8)]=(196,220,250,255);a[b]=(120,156,220,255)
    a[:2]=(150,180,232,255);a[-2:]=(60,34,26,255);a[:,:3]=(74,42,32,255);a[:,-3:]=(74,42,32,255);return Image.fromarray(a)
def stone(w,h):
    r=random.Random(w*h);i=Image.new('RGBA',(w,h),(214,206,192,255));d=ImageDraw.Draw(i)
    for y in range(-4,h,11):
        x=-r.randint(0,14)
        while x<w:
            q=r.randint(14,26);k=r.uniform(.78,1.0);c=tuple(int(v*k) for v in(196,186,172));d.rounded_rectangle((x,y,x+q-2,y+9),3,fill=c);d.line((x+3,y+1,x+q-6,y+1),fill=tuple(min(255,int(v*1.12)) for v in c));x+=q
    d.rectangle((0,0,w-1,h-1),outline=(108,98,92));return i
def timber(w,h,base=(150,94,54)):
    i=Image.new('RGBA',(w,h),(*base,255));d=ImageDraw.Draw(i)
    for y in range(0,h,9): d.line((0,y,w,y),fill=tuple(int(v*.62) for v in base));d.line((0,y+1,w,y+1),fill=tuple(min(255,int(v*1.2)) for v in base))
    r=random.Random(w+h)
    for k in range(w*h//700): x,y=r.randrange(w),r.randrange(h);d.line((x,y//9*9+5,x+r.randint(4,14),y//9*9+5),fill=tuple(int(v*.85) for v in base))
    return i
def flowers(w,c=(214,48,60)):
    i=Image.new('RGBA',(w,14));d=ImageDraw.Draw(i);r=random.Random(w);d.rectangle((0,8,w-1,13),fill=(112,68,42),outline=(58,34,24))
    for x in range(1,w-3,4): d.ellipse((x-1,3,x+4,9),fill=(62,124,66));
    for x in range(1,w-3,4): y=r.randint(1,5);d.ellipse((x,y,x+3,y+3),fill=c if r.random()<.7 else (255,240,240))
    return i
def shutwin(c,w=26,h=26,box=True):
    i=Image.new('RGBA',(w+26,h+12));i.alpha_composite(window(w,h),(13,0));d=ImageDraw.Draw(i)
    for x in(0,w+14):
        d.rectangle((x,0,x+11,h-1),fill=c,outline=tuple(int(v*.5) for v in c))
        for y in range(4,h-3,4): d.line((x+2,y,x+9,y),fill=tuple(int(v*.72) for v in c))
    if box: i.alpha_composite(flowers(w+6),(10,h-3))
    return i
def rail(w):
    i=Image.new('RGBA',(w,30));d=ImageDraw.Draw(i);d.rectangle((0,8,w-1,29),fill=(118,70,42),outline=(56,32,22))
    for x in range(3,w-4,12):
        d.rectangle((x,11,x+8,26),fill=(158,100,58),outline=(92,54,34));hx=x+4
        d.point([(hx-1,16),(hx+1,16)],fill=(56,32,22));d.line((hx-2,17,hx+2,17),fill=(56,32,22));d.line((hx-1,18,hx+1,18),fill=(56,32,22));d.point((hx,19),fill=(56,32,22))
    d.rectangle((0,6,w-1,10),fill=(136,84,50),outline=(56,32,22));return i
def chalet(X,Y,Wp,Hp,DX,name,tint,shut,seed,size):
    R=np.zeros((H*T,W*T,4),'u1');big=Hp>9*T;fl=54 if big else 12;pitch=int(Wp*.2);ye=Y+Hp-64-fl;cx=X+Wp/2;ya=ye-pitch;B=ye-(Y-12)
    im=Image.fromarray(R);im.alpha_composite(stone(Wp,64),(X,Y+Hp-64));tw=timber(Wp,fl+pitch+4);M=Image.new('L',tw.size);ImageDraw.Draw(M).polygon([(Wp/2,0),(Wp,pitch),(Wp,fl+pitch+4),(0,fl+pitch+4),(0,pitch)],fill=255)
    im.paste(tw,(X,ya),M);d=ImageDraw.Draw(im)
    for bx in(X,X+Wp-9): d.rectangle((bx,ye,bx+8,Y+Hp-64),fill=(96,58,38),outline=(52,30,22))
    d.rectangle((X,Y+Hp-66,X+Wp-1,Y+Hp-60),fill=(96,58,38),outline=(52,30,22));d.rectangle((X,Y+Hp-5,X+Wp-1,Y+Hp-1),fill=(120,112,106))
    # ground floor windows and door
    n=0
    for wx in range(X+14,X+Wp-56,66):
        if big and (wx+52<DX-10 or wx>DX+74): im.alpha_composite(shutwin(shut),(wx,Y+Hp-52))
    if not big:
        for a0,a1 in((X,DX-6),(DX+70,X+Wp)): im.alpha_composite(shutwin(shut),(int((a0+a1)/2-26),Y+Hp-52))
    d.rectangle((DX-6,Y+Hp-56,DX+69,Y+Hp-1),fill=(96,58,38),outline=(48,28,20));dr=plank(30,50,(166,104,60));im.paste(dr,(DX+1,Y+Hp-50));im.paste(dr,(DX+33,Y+Hp-50))
    d.ellipse((DX+22,Y+Hp-48,DX+42,Y+Hp-28),outline=(50,120,62),width=5);d.rectangle((DX+29,Y+Hp-32,DX+35,Y+Hp-27),fill=(206,44,50))
    for q in(25,36): d.ellipse((DX+q,Y+Hp-24,DX+q+3,Y+Hp-21),fill=(255,214,110))
    # upper floor, balcony with heart cut-outs, geraniums
    if big:
        for wx in range(X+26,X+Wp-70,72): im.alpha_composite(shutwin(shut,24,24,False),(wx,ye+4))
        im.alpha_composite(rail(Wp-20),(X+10,Y+Hp-94))
        for fx in range(X+16,X+Wp-60,64):
            if fx+48<DX-50 or fx>DX+110: im.alpha_composite(flowers(48),(fx,Y+Hp-97))
    gw=shutwin(shut,22 if big else 18,22 if big else 16,not big)
    if pitch>60: im.alpha_composite(gw,(int(cx-gw.width/2),ya+30))
    # snowy gable roof
    A=np.asarray(im).copy();x0,x1=X-18,X+Wp+18;xs=np.arange(x0,x1);u=np.abs(xs-cx);yf=ya+u/(Wp/2)*pitch
    ys=np.arange(H*T)[:,None];on=(ys<=yf[None]+1)&(ys>=yf[None]-B);v=ys-(yf[None]-B);U=np.broadcast_to(u[None],on.shape)
    t0=np.array(tint,'f4');row=(U//13).astype(int);col=((v+(row%2)*9)//18).astype(int);k=.82+.3*((row*7+col*13+seed)%5)/5
    c=t0*k[...,None];line=(U%13<1.5)|(((v+(row%2)*9)%18)<1.5);c=np.where(line[...,None],t0*.5,c)
    ns=(noise(32,seed+60)*.65+noise(8,seed+61)*.35)[:,x0:x1];um=U.max();sn=ns*1.0+.30-.62*(U/um)**1.6>.30;sn|=v<16
    sc=np.where((xs<cx)[None,:,None],np.array((240,247,255.)),np.array((212,226,248.)));lip=sn&~shift(sn,-4);sc=np.where(lip[...,None],np.array((158,188,234.)),sc);c=np.where(sn[...,None],sc,c)
    rid=np.abs(xs-cx)<3;c=np.where(rid[None,:,None],np.array((250,253,255.)),c)
    seg=A[:,x0:x1];seg[on]=np.concatenate([np.clip(c,0,255),np.full(c.shape[:2]+(1,),255)],-1).astype('u1')[on]
    rng2=np.random.default_rng(seed);
    fb=(ys>yf[None]-3)&(ys<=yf[None]+9);seg[fb]=(104,62,40,255);seg[(ys>yf[None]+8)&(ys<=yf[None]+10)]=(50,28,20,255)
    cap=(ys>yf[None]-12-2*np.sin(xs/9+seed)[None])&(ys<=yf[None]-1+2*np.sin(xs/7)[None]);seg[cap]=(244,250,255,255);cb=(ys>yf[None]-1+2*np.sin(xs/7)[None])&(ys<=yf[None]+1+2*np.sin(xs/7)[None]);seg[cb]=(164,192,236,255)
    ic=np.zeros(len(xs))
    for q in range(6,len(xs)-6,1):
        if rng2.random()<.07:
            L=rng2.integers(5,13)
            for w0 in(-1,0,1): ic[q+w0]=max(ic[q+w0],L*(1 if w0==0 else .5))
    seg[(ys>yf[None]+9)&(ys<=yf[None]+9+ic[None])]=(200,226,255,255)
    side=np.zeros_like(on);side[:,0:2]=on[:,0:2];side[:,-2:]=on[:,-2:];seg[side]=(120,150,206,255)
    A[:,x0:x1]=seg;im=Image.fromarray(A)
    ch=stone(30,46);cd=ImageDraw.Draw(ch);cd.rectangle((0,0,29,45),outline=(84,76,72));cd.rectangle((0,0,29,8),fill=(240,247,255));cd.line((0,9,29,9),fill=(160,188,232))
    chx=int(cx+Wp*.24);chy=int(ya-B+.48*pitch+B*.3)-30;im.alpha_composite(ch,(chx,chy));CHIM.append((chx+15,chy))
    if name:
        sb=signboard(name,size);im.alpha_composite(sb,(int(DX+32-sb.width/2),Y+Hp-64-sb.height+10))
    return im
CHIM=[]
SHUT={'hall':(170,44,48),'cafe':(52,112,72),'home':(170,44,48),'games':(58,86,150),'cinema':(150,36,50),'office':(52,112,96),'team1':(58,96,160),'team2':(176,50,54),'team3':(58,120,76),'team4':(196,132,48),'wc':(90,124,150)}
def building(key,name,x,y,w,h,doorx,floor,wall,tint,size=13):
    X,Y,Wp,Hp=x*T,y*T,w*T,h*T
    s=Image.new('RGBA',(Wp+16,30),(40,50,110,70));ground.alpha_composite(s,(X-8,Y+Hp-14))
    for j in range(y+1,y+h):
        for i in range(x,x+w): ground.paste(floor[(i+j)%len(floor)],(i*T,j*T))
    # back wall
    bw=Image.new('RGBA',(Wp,2*T+8),(*wall,255));d=ImageDraw.Draw(bw);dk=tuple(int(c*.86) for c in wall)
    [d.line((0,q,Wp,q),fill=dk) for q in range(0,2*T,9)]
    d.rectangle((0,2*T-8,Wp,2*T+2),fill=(92,56,38));d.line((0,2*T-8,Wp,2*T-8),fill=(140,92,60));d.rectangle((0,2*T+3,Wp,2*T+7),fill=(0,0,0,50))
    ground.alpha_composite(bw,(X,Y))
    wood=(82,48,34);dd=ImageDraw.Draw(ground)
    dd.rectangle((X,Y-14,X+Wp-1,Y+2),fill=wood);dd.rectangle((X-4,Y-20,X+Wp+3,Y-10),fill=(236,245,255));dd.line((X-4,Y-10,X+Wp+3,Y-10),fill=(150,180,232))
    for sx in(X,X+Wp-12): dd.rectangle((sx,Y-10,sx+11,Y+Hp-1),fill=wood,outline=(48,28,20));dd.line((sx+3,Y,sx+3,Y+Hp-8),fill=(120,76,52))
    fr=stone(Wp,T);ground.alpha_composite(fr,(X,Y+Hp-T));dd.rectangle((X,Y+Hp-T,X+Wp-1,Y+Hp-T+7),fill=wood);dd.rectangle((X,Y+Hp-T,X+Wp-1,Y+Hp-1),outline=(48,28,20))
    DX=doorx*T
    for i in(0,1): ground.paste(floor[(doorx+i+y+h-1)%len(floor)],(DX+i*T,Y+Hp-T))
    dd.rectangle((DX-5,Y+Hp-T,DX,Y+Hp-1),fill=(140,92,60));dd.rectangle((DX+2*T,Y+Hp-T,DX+2*T+5,Y+Hp-1),fill=(140,92,60))
    dd.rectangle((DX+6,Y+Hp-12,DX+58,Y+Hp+2),fill=(150,40,44),outline=(96,24,30))
    coll[y:y+2,x:x+w]=True;coll[y:y+h,x]=True;coll[y:y+h,x+w-1]=True;coll[y+h-1,x:x+w]=True;coll[y+h-1,doorx:doorx+2]=False
    busy[y-1:y+h+1,max(0,x-1):x+w+1]=True
    # closed look (roof + facade)
    R=chalet(X,Y,Wp,Hp,DX,name,(112,70,52) if key not in('games','office','wc') else (92,80,82),SHUT[key],len(roofs)*3+2,size)
    roofs[key]=R;AREAS['roof-'+key]=(x,y+1,w,h-1);INFO[key]=(x,y,w,h,doorx)
AREAS={};INFO={}
def wallput(sp,cx,ty): ground.alpha_composite(sp,(int(cx*T-sp.width/2),int(ty*T)))
def furn(sp,cx,by,solid=True):
    x=int(cx*T-sp.width/2);y=int(by*T-sp.height);ground.alpha_composite(sp,(x,y))
    if solid:
        a,b=int(round(x/T+.15)),int(math.ceil((x+sp.width)/T-.15));hh=max(1,round(sp.height/T-.35));coll[int(by)-hh:int(by),a:max(b,a+1)]=True
def rug(x,y,w,h,c1,c2):
    d=ImageDraw.Draw(ground);d.rectangle((x*T,y*T,(x+w)*T-1,(y+h)*T-1),fill=c1,outline=c2,width=3);d.rectangle((x*T+7,y*T+7,(x+w)*T-8,(y+h)*T-8),outline=c2,width=2)
def fireplace():
    i=brick(84,72);d=ImageDraw.Draw(i);d.rectangle((0,0,83,71),outline=(48,28,20));d.rectangle((-1,0,84,10),fill=(120,76,52));d.rectangle((16,28,67,71),fill=(30,20,24));
    return i
fire=[D(1500,868,1555,937),D(1616,868,1670,937),D(1732,868,1786,937)]
def flame(cx,by,solid=True):
    anims.append(('fire',cx-1,by-2.15));
    if solid: coll[int(by)-1,int(cx-1):int(cx+1)]=True
wood1=[t(rb,3,14)];wood2=[t(rb,5,14),t(rb,6,14)];light=[t(rb,0,14)];carp=[t(rb,12,15)];blue=[t(rb,12,14)];tile=[t(rb,8,14)];dark=[t(rb,2,14)]
def bed(c):
    i=Image.new('RGBA',(34,58));d=ImageDraw.Draw(i);d.rectangle((0,0,33,57),fill=(116,70,44),outline=(58,34,24));d.rectangle((3,6,30,53),fill=(240,244,250));d.rounded_rectangle((6,8,27,19),3,fill=(255,255,255),outline=(190,200,220))
    d.rectangle((3,23,30,53),fill=c);d.rectangle((3,23,30,28),fill=tuple(min(255,int(v*1.3)) for v in c));
    for q in range(33,53,8): d.line((3,q,30,q),fill=tuple(int(v*.8) for v in c))
    return i
# ---------- buildings ----------
building('hall','VILLAGE HALL',42,16,16,11,49,wood2,(206,152,100),(120,72,56))
building('cafe','FONDUE & COCOA',22,17,14,10,28,wood1,(196,142,92),(84,92,110))
building('home',"ESHAN'S CHALET",64,16,16,11,71,light,(216,164,110),(138,62,54))
building('games','GAME LODGE',18,35,17,12,26,blue,(92,96,150),(84,78,124))
building('cinema','ALPINE CINEMA',65,35,17,12,73,carp,(110,40,48),(116,46,56))
building('office','THE WORK CABIN',29,52,14,11,35,wood2,(200,148,98),(70,100,96))
HOMES=[(28,(212,162,110),(70,92,128),(64,96,164),light),(37,(196,140,94),(130,62,66),(170,52,58),wood2),(55,(204,154,104),(72,108,76),(60,120,80),wood1),(64,(220,172,118),(150,104,52),(186,130,50),light)]
for n,(hx,wc,tc,bc,fl) in enumerate(HOMES): building('team%d'%(n+1),'',hx,67,8,8,hx+3,fl,wc,tc,10)
building('wc','RESTROOM',54,57,8,6,57,tile,(214,226,236),(72,104,126),11)
# Town hall: long table, screen
scr=t(mi,0,4,3,2,True);scr=scr.resize((scr.width*3//2,scr.height*3//2),0);wallput(scr,50,16.15)
for k in(44.5,55.5): wallput(window(34,34),k,16.35)
big=t(tb,0,20,3,3,True)
def longtable(cx,by,n):
    a=t(tb,0,20,1,3);m=t(tb,1,20,1,3);b=t(tb,2,20,1,3);i=Image.new('RGBA',((n+2)*T,3*T));i.alpha_composite(a,(0,0));i.alpha_composite(b,((n+1)*T,0))
    for q in range(n): i.alpha_composite(m,((q+1)*T,0))
    return i.crop(i.getbbox())
rug(45,19,10,6,(126,40,48),(206,160,92))
furn(longtable(0,0,4),50,23.6);chair=t(se,0,12,1,2,True);
for k in(47.7,49.2,50.8,52.3): furn(t(se,7,9,1,2,True) if False else t(se,0,9,1,2,True),k,20.7,False)
for k in(47.7,49.2,50.8,52.3): furn(t(se,4,9,2,2,True).crop((0,0,32,60)) if False else t(se,3,12,1,1,True) if False else t(se,8,11,1,1,True),k,24.6,False)
for k,dish in((48.4,t(mi,3,9)),(50,t(mi,2,9)),(51.7,t(mi,1,10))): ground.alpha_composite(dish,(int(k*T-16),int(21.5*T)))
for k in(43.8,56.2): furn(t(de,6,6,1,2,True),k,19.1);
furn(t(of,10,1,2,3,True),44.6,26-.9) if False else None
furn(D(1175,160,1263,296),55.6,25.8);furn(t(de,7,6,1,2,True),44,25.9)
# Cafe
cnt=t(tb,5,9,3,2,True);furn(cnt,25.5,21.1);furn(cnt,28.2,21.1);ground.alpha_composite(t(mi,6,4,1,1),(24*T+20,19*T+12));ground.alpha_composite(t(mi,7,5,1,1),(25*T+22,19*T+10))
for k,ds in((27,(4,9)),(27.9,(3,10)),(28.8,(1,9))): ground.alpha_composite(t(mi,*ds),(int(k*T)-6,19*T+14))
wallput(t(of,5,1,2,2,True),24.6,17.05);wallput(t(of,5,1,2,2,True),27,17.05);wallput(signboard('FONDUE  COCOA  CAKE',9,snow=False),29.8,17.35)
furn(fireplace(),33.4,19.3);flame(33.4,19.35,False)
for cx,by in((25,24.6),(31.2,24.6)): 
    furn(t(tb,3,14,1,1,True).resize((46,46),0),cx,by);furn(t(se,1,13,1,1,True) if False else t(se,1,12,1,2,True),cx-1.25,by,False);furn(t(se,2,12,1,2,True),cx+1.25,by,False);ground.alpha_composite(t(mi,8,5),(int(cx*T-18),int(by*T-50)))
furn(t(se,4,3,2,2,True) if False else t(se,3,4,3,2,True),32.9,22.3);furn(t(de,6,6,1,2,True),23.7,25.8)
# ---------- the party chalet ----------
def tintred(sp,c=(196,52,56)):
    a=np.asarray(sp).copy();l=a[...,:3].astype('f4').mean(-1)/150
    for q in range(3): a[...,q]=np.clip(l*c[q],0,255)
    return Image.fromarray(a.astype('u1'))
gx0,gy0=64*T,16*T
# log wall, darker and warmer
lw=timber(16*T-24,2*T-8,(138,82,48));ground.alpha_composite(lw,(gx0+12,gy0+2))
exec(open('./desi.py').read())
qa=qaleen(372,196);ground.alpha_composite(qa,(int(72*T-qa.width/2),int(19.12*T)));dd=ImageDraw.Draw(ground)
trk=truckart(16*T-24);ground.alpha_composite(trk,(gx0+12,gy0+2))
# grand fireplace
fp=stone(176,110);fd=ImageDraw.Draw(fp);fd.rectangle((46,42,129,109),fill=(28,18,20),outline=(84,60,48),width=3);fd.pieslice((46,22,129,84),180,360,fill=(28,18,20),outline=(84,60,48))
fd.rectangle((0,16,175,27),fill=(122,72,42),outline=(56,32,22));fd.line((2,18,173,18),fill=(170,112,68))
def sock(c):
    i=Image.new('RGBA',(16,24));d=ImageDraw.Draw(i);d.rectangle((3,4,10,17),fill=c);d.rounded_rectangle((3,14,15,22),3,fill=c);d.rectangle((2,0,11,5),fill=(246,248,252));return i
for q,c in enumerate(((200,40,48),(46,128,72),(200,40,48),(46,128,72))): fp.alpha_composite(sock(c),((6,25,136,155)[q],28))
def candle():
    i=Image.new('RGBA',(8,18));d=ImageDraw.Draw(i);d.rectangle((2,7,5,17),fill=(250,240,214));d.ellipse((1,0,6,8),fill=(255,190,70));d.ellipse((2,2,5,6),fill=(255,246,190));return i
for q in(10,24,146,160): fp.alpha_composite(candle(),(q,-0))
ground.alpha_composite(fp,(int(72*T-88),19*T-110));gl=D(38,848,155,890);gl=gl.resize((150,gl.height*150//gl.width),0);ground.alpha_composite(gl,(int(72*T-75),19*T-96))
coll[18,69:75]=True;anims.append(('fire',71,19-2.15));busy[17:26,65:79]=True
# windows with the snow outside, wreaths, pictures, shelves
def nightwin():
    i=Image.new('RGBA',(44,40),(66,38,26,255));d=ImageDraw.Draw(i);d.rectangle((4,4,39,33),fill=(38,54,112));d.polygon([(4,33),(14,18),(22,28),(31,15),(39,30),(39,33)],fill=(206,222,250))
    for a0,b0 in((9,8),(18,12),(27,7),(35,12),(12,14),(24,18)): d.point([(a0,b0),(a0+1,b0)],fill=(255,255,255))
    d.line((21,4,21,33),fill=(66,38,26),width=2);d.rectangle((0,33,43,39),fill=(240,247,255));return i
def wreath():
    i=Image.new('RGBA',(26,28));d=ImageDraw.Draw(i);d.ellipse((1,1,24,24),outline=(44,120,62),width=6)
    for a0 in range(0,360,45): x0=12+9*math.cos(math.radians(a0));y0=12+9*math.sin(math.radians(a0));d.ellipse((x0-1,y0-1,x0+2,y0+2),fill=(222,44,52))
    d.polygon([(6,20),(12,23),(18,20),(18,27),(12,24),(6,27)],fill=(222,44,52));return i
for k in(67.66,76.34): wallput(jharokha(),k,16.42)
ground.alpha_composite(rabab(),(int(68.83*T-13),int(16.5*T)));wallput(chakra().resize((28,28),0),75.17,16.75)
furn(t(of,10,1,2,3,True),78.0,19.0);furn(t(of,10,1,2,3,True).transpose(0),66.0,19.0)
# seats for everyone, all looking at the fire
sf=tintred(t(se,3,0,3,2,True),(34,122,98));
for k in(68.2,75.7):
    furn(sf,k,21.0,False)
    for o0,c in((-1.0,((214,60,70),(250,200,70),(255,240,200))),(1.0,((230,140,40),(120,24,60),(255,240,200)))):
        tk=takia(*c).resize((30,17),0);ground.alpha_composite(tk,(int((k+o0)*T-15),int(20.12*T)))
furn(peerhi((160,34,60),(250,196,60)),68.5,23.5,False);furn(peerhi((28,92,120),(250,196,60)),75.5,23.5,False)
for k,c in((69.7,((180,34,54),(250,196,60),(255,236,190))),(71.0,((26,100,96),(250,196,60),(240,120,60))),(73.0,((26,100,96),(250,196,60),(240,120,60))),(74.3,((180,34,54),(250,196,60),(255,236,190)))): furn(takia(*c),k,24.95,False)
for k in(69.62,74.38): furn(fanoos(),k,19.75,False)
furn(samovar(),78.12,21.9);coll[21,77:79]=True
# the feast
furn(longtable(0,0,1),77.4,26.0);aj=ajrak(84,58);ground.alpha_composite(aj,(int(77.4*T-42),int(23.35*T)))
for x0,y0,q in((76.0,23.45,'naan'),(77.55,23.5,'karahi'),(76.75,24.2,'biryani')): ground.alpha_composite(dish(q),(int(x0*T),int(y0*T)))
# the tree and a pile of presents
bt=D(1175,160,1263,296);bt=bt.resize((bt.width*3//2,bt.height*3//2),0);furn(bt,66.6,25.9,False);coll[24:26,65:68]=True
for a0,b0,c in((68.3,25.5,(845,620,883,655)),(68.9,25.95,(893,660,925,693)),(69.5,25.6,(845,575,877,610)),(65.5,25.98,(785,570,818,600)),(67.9,25.98,(785,620,803,655))): furn(D(*c),a0,b0,False)
coll[25,68:70]=True
for x0,n in((65,4),(75,4)): anims.append(('Iy',x0,16,n))
# firelight: amber pool from the hearth, soft dusk in the corners
rg=(65*T-20,16*T,79*T+20,26*T);ar=np.asarray(ground).copy();sub=ar[rg[1]:rg[3],rg[0]:rg[2],:3].astype('f4');yy2,xx2=np.mgrid[0:sub.shape[0],0:sub.shape[1]]
def pool(cx,cy,rad): return np.clip(1-np.hypot((xx2+rg[0]-cx*T)/1.35,yy2+rg[1]-cy*T)/(rad*T),0,1)
g1=pool(72,19,6.2);g2=np.maximum(pool(66.6,24.4,3),pool(77.2,24.6,3))*.55;lt=np.clip(.70+.52*g1+.36*g2,0,1.18)[...,None]
sub=sub*lt*np.array([1.06,.97,.86])+np.array([46,22,2])*np.maximum(g1,g2)[...,None]**1.4;ar[rg[1]:rg[3],rg[0]:rg[2],:3]=np.clip(sub,0,255).astype('u1')
ground.paste(Image.fromarray(ar))
# Game house: 4 stations with coloured rugs
GT=[]
cols=[((150,52,58),'CODENAMES'),((60,120,74),'GARTIC PHONE'),((60,96,160),'SKRIBBL'),((176,120,44),'SMASH KARTS')]
for n,(gx,gy) in enumerate(((20,38),(28.5,38),(20,42),(28.5,42))):
    gx=int(gx);c,nm=cols[n];rug(gx,gy,5,3,c,(236,214,160));furn(t(tb,2,17,2,2,True),gx+2.5,gy+2)
    ground.alpha_composite(t(mi,0,0,1,1),(int((gx+1.75)*T),int(gy*T+4)));ground.alpha_composite(t(mi,2,0,1,1),(int((gx+2.5)*T),int(gy*T+6)))
    furn(t(se,2,12,1,2,True),gx+4.4,gy+2,False);furn(t(se,1,12,1,2,True),gx+.6,gy+2,False)
    l=label(nm,1,size=9);ground.alpha_composite(l,(int((gx+2.5)*T-l.width/2),int((gy+3)*T-l.height-5)));GT.append((gx,gy,5,3))
wallput(signboard('PICK A TABLE, PRESS SPACE',10,snow=False),26.5,35.4)
for k in(20.5,32.5): wallput(t(de,8,2,1,2,True),k,35.4)
# Cinema
def screen(w,h):
    i=Image.new('RGBA',(w,h),(24,22,30,255));d=ImageDraw.Draw(i);d.rectangle((6,6,w-7,h-7),fill=(214,228,250));d.rectangle((6,6,w-7,h//2),fill=(228,238,255))
    l=label('NOW SHOWING',1,size=16,fg=(60,60,110),outline=(228,238,255));i.alpha_composite(l,((w-l.width)//2,(h-l.height)//2));return i
wallput(screen(12*T,58),73.5,35.05)
for k in(66.4,80.6):
    c=Image.new('RGBA',(30,60),(150,24,36,255));d=ImageDraw.Draw(c)
    for q in range(0,30,6): d.line((q,0,q,60),fill=(106,14,26),width=2)
    wallput(c,k,35.05)
SO=t(se,3,4,3,2,True);red=np.asarray(SO).copy();lum=red[...,:3].astype('f4').mean(-1)/170;red[...,0]=np.clip(lum*226,0,255);red[...,1]=np.clip(lum*170,0,255);red[...,2]=np.clip(lum*96,0,255);SO=Image.fromarray(red.astype('u1'))
for by in(40.5,42.5,44.5):
    for cx in(69.0,78.0): furn(SO,cx,by,False)
    furn(SO,73.5,by,False) if by<44 else None
furn(cnt,67.8,46-.05) if False else None
# Lodge: beds
def bed(c):
    i=Image.new('RGBA',(34,58));d=ImageDraw.Draw(i);d.rectangle((0,0,33,57),fill=(116,70,44),outline=(58,34,24));d.rectangle((3,6,30,53),fill=(240,244,250));d.rounded_rectangle((6,8,27,19),3,fill=(255,255,255),outline=(190,200,220))
    d.rectangle((3,23,30,53),fill=c);d.rectangle((3,23,30,28),fill=tuple(min(255,int(v*1.3)) for v in c));
    for q in range(33,53,8): d.line((3,q,30,q),fill=tuple(int(v*.8) for v in c))
    return i
lap=t(mi,2,0,1,1)
def desk(cx,by): furn(t(tb,2,17,2,2,True),cx,by);ground.alpha_composite(lap,(int(cx*T-14),int(by*T-58)));furn(t(se,1,9,1,2,True) if False else t(se,8,11,1,1,True),cx,by+.75,False)
for cx,by in((31.6,56.9),(36,56.9),(40.4,56.9),(31.6,59.7),(40.4,59.7)): desk(cx,by)
wb=t(mi,3,4,3,2,True);wallput(wb.resize((wb.width*4//5,wb.height*4//5),0),36,52.05);wallput(window(30,30),32,52.35);wallput(window(30,30),40,52.35);wallput(t(mi,8,7,1,1,True),34,52.4)
furn(t(de,6,6,1,2,True),30.6,61.8);furn(D(1520,160,1610,296),41.1,61.8) if False else furn(t(de,7,6,1,2,True),41.4,61.8);furn(fireplace(),39.2,54.2) if False else None;rug(34,58,4,3,(140,44,48),(236,214,170))
for n,(hx,wc,tc,bc,fl) in enumerate(HOMES):
    rug(hx+3,70,2,3,tuple(int(v*.8) for v in bc),(236,220,180));furn(bed(bc),hx+1.75,70.9);wallput(window(30,30),hx+4,67.3)
    furn(t(tb,2,17,2,2,True),hx+6,70.6);ground.alpha_composite(lap,(int((hx+6)*T-14),int(70.6*T-58)));furn(t(se,8,11,1,1,True),hx+6,71.3,False)
    wallput(t(de,(2,3,2,3)[n],(0,0,2,0)[n],1,1,True),hx+2.2,67.25);furn(t(de,(6,7,3,4)[n],6,1,2,True),hx+1.6,73.9);furn((D(1520,160,1610,296),D(1175,160,1263,296),D(1405,160,1493,296),D(1290,150,1380,296))[n].resize((52,80),0),hx+6.3,73.9)
# Restroom
for k in(55.6,57.1): furn(t(of,5,4,1,2,True),k,60.2)
for k in(56.35,57.95): ImageDraw.Draw(ground).rectangle((int(k*T)-3,58*T,int(k*T)+3,60*T),fill=(150,176,196),outline=(96,120,146))
furn(t(of,3,4,1,2,True),59.4,59.9);furn(t(of,3,4,1,2,True),60.45,59.9);wallput(t(of,0,4,1,1,True),59.4,57.4);wallput(t(of,0,4,1,1,True),60.4,57.4)
# ---------- square ----------
tr=D(1175,160,1263,296);tr=tr.resize((tr.width*2,tr.height*2),0);put(tr,50,49.6,1.6,(48,47,4,3));busy[44:52,46:54]=True
for a,b,c in((47.7,50.1,(785,620,803,655)),(48.6,50.5,(845,620,883,655)),(51.4,50.5,(893,660,925,693)),(52.4,50.1,(785,570,818,600)),(50,50.7,(845,575,877,610))): furn(D(*c),a,b,False)
coll[49,48:52]=True
st1=D(848,318,1012,502);st2=D(1080,318,1242,465)
goods=D(1292,480,1414,502);good2=D(1292,325,1414,350)
for cx,gs in((42.2,goods),(57.8,good2)):
    put(st1,cx,42,2,(int(cx-2.2),40,5,2));ground.alpha_composite(gs,(int(cx*T-gs.width/2),int(40.35*T)))
bench=t(se,0,11,2,1,True)
for cx,by in((45.6,53.3),(54.6,53.3),(43,45.4),(57,45.4)): furn(bench,cx,by,False)
def lamp():
    i=Image.new('RGBA',(26,70));d=ImageDraw.Draw(i);d.rectangle((11,20,14,66),fill=(48,50,66),outline=(28,30,44));d.rectangle((7,62,18,69),fill=(48,50,66),outline=(28,30,44));d.rectangle((5,4,20,22),fill=(48,50,66));d.rectangle((8,7,17,19),fill=(255,222,120));d.rectangle((10,9,14,16),fill=(255,248,206));d.rectangle((3,2,22,5),fill=(236,245,255));return i
glow=Image.new('RGBA',(110,110));
for r in range(54,2,-3): 
    g=Image.new('RGBA',(110,110));ImageDraw.Draw(g).ellipse((55-r,55-r,55+r,55+r),fill=(255,206,110,7));glow.alpha_composite(g)
LP=lamp()
def lampat(x,y):
    ground.alpha_composite(glow,(int(x*T-55),int(y*T-80)));put(LP,x,y,1,(int(x),int(y)-1,1,1))
for x,y in((46.5,58),(53.5,81),(46.5,81),(46.5,68.5),(53.5,68.5),(45.8,74.4),(54,74.4),(36.5,80),(63,80),(53.5,34),(46.5,34),(30.5,32),(38.5,32),(64.5,32),(69.5,32),(38.5,46),(62.5,46),(46.5,87),(53.5,87),(28.5,61),(45.5,62),(64.5,82),(60.5,55)): lampat(x,y)
# ---------- arrival pier ----------
dk=cs.crop((int(35*T),int(19*T),int(38*T),int(21*T)))
for j in range(87,98):
    for i in range(47,53): ground.paste(dk.crop(((i%3)*T,0,(i%3)*T+T,T)),(i*T,j*T));coll[j,i]=False;busy[j,i]=True
ft=t(cs,35,21,3,1)
for i in range(47,53,3): ground.alpha_composite(ft,(i*T,98*T))
pd=ImageDraw.Draw(ground)
for j in range(89,99,3):
    for x in(47*T-7,53*T-3): pd.rectangle((x,j*T-22,x+9,j*T+6),fill=(92,58,40),outline=(48,28,20));pd.rectangle((x-1,j*T-26,x+10,j*T-20),fill=(236,245,255))
coll[88:98,46]=True;coll[88:98,53]=True;coll[98,46:54]=True
def boat():
    i=Image.new('RGBA',(120,64));d=ImageDraw.Draw(i);d.polygon([(2,24),(118,24),(102,56),(20,56)],fill=(146,46,48),outline=(70,22,30));d.rectangle((2,20,118,28),fill=(236,245,255),outline=(120,150,210));d.rectangle((44,2,82,22),fill=(228,214,184),outline=(80,56,44));d.rectangle((50,7,60,16),fill=(120,180,230));d.rectangle((66,7,76,16),fill=(120,180,230))
    l=label('JOJOBA',1,size=11);i.alpha_composite(l,(36,34));return i
ground.alpha_composite(boat(),(int(54.2*T),94*T));ground.alpha_composite(boat().transpose(0),(0,0)) if False else None
# welcome arch over the avenue
def arch():
    i=Image.new('RGBA',(300,150));d=ImageDraw.Draw(i)
    for x in(8,276): d.rectangle((x,30,x+15,149),fill=(104,64,44),outline=(48,28,20));d.line((x+4,32,x+4,148),fill=(146,96,64))
    b=plank(292,74,(118,72,48));i.alpha_composite(b,(4,24));l1=label('Welcome to',1,size=15);l2=label('JOJOBA Town',1,size=32,fg=(255,214,110));i.alpha_composite(l1,((300-l1.width)//2,27));i.alpha_composite(l2,((300-l2.width)//2,49))
    r=random.Random(3);x=0
    while x<300: w=r.randint(12,26);d.ellipse((x-4,10+r.randint(0,4),x+w+4,30),fill=(236,245,255));x+=w
    d.line((2,30,298,30),fill=(170,200,240));return i
put(arch(),50,85,1,None);coll[84,45]=True;coll[84,54]=True
# ---------- lake ----------
hole=Image.new('RGBA',(64,40));hd=ImageDraw.Draw(hole);hd.ellipse((0,0,63,39),fill=(226,240,255));hd.ellipse((5,5,58,34),fill=(66,104,214));hd.ellipse((10,9,40,20),fill=(98,146,240))
HO=((70.5,57),(76.5,59))
for x,y in HO: ground.alpha_composite(hole,(int(x*T-32),int(y*T-20)));coll[int(y)-1 if y%1 else int(y)-1:int(y)+1,int(x-1):int(x)+1]=True
rod=D(818,845,850,928);put(rod,72.3,58,1);put(rod.transpose(0),75,60,1)
coll[56:58,69:72]=False;coll[56:58,70:71]=True;coll[58:60,75:78]=False;coll[58:60,76:77]=True
flame(68.0,56.2) if False else None
flame(79.0,64.6) if False else None
ls=signboard('FROZEN LAKE',11);put(ls,64.2,54.4,.9,(63,53,2,1)) if False else None
flame(73.5,55.0);furn(t(se,0,11,2,1,True),71.2,54.9,False)
# ---------- campfire lounge ----------
flame(33,83.2)
for x,y in((30.7,82.9),(35.3,82.9)): furn(D(1352,657,1428,697) if False else bench,x,y,False)
furn(bench,33,81.2,False);furn(bench,33,85.4,False);busy[79:87,28:39]=True
put(D(818,845,885,928),38.3,81,1,(37,80,2,1))
# ---------- santa ----------
slg=D(1060,68,1212,140);slg=slg.resize((slg.width*3//2,slg.height*3//2),0) if False else slg
put(slg,69,84,1.2,(67,83,4,1));put(D(1256,68,1306,118),72.4,83.4,1,(72,82,1,1));put(D(1256,68,1306,118).transpose(0),65.5,83.6,1,(65,82,1,1))
flame(69,69.2) if False else None
for k,(a,b) in enumerate(((66.6,85.2),(70.7,85.4),(71.5,85.1))): furn(D(*((893,660,925,693),(845,620,883,655),(845,575,877,610))[k]),a,b,False)
flame(74.5,74.2) if False else None
busy[78:87,63:75]=True
# ---------- clock tower ----------
def tower():
    i=Image.new('RGBA',(150,300));d=ImageDraw.Draw(i);i.alpha_composite(stone(92,190),(29,108));i.alpha_composite(timber(104,54,(140,88,52)),(23,92));d.rectangle((23,92,126,145),outline=(56,32,22))
    d.polygon([(75,0),(140,96),(10,96)],fill=(110,66,48),outline=(56,32,22))
    d.polygon([(75,0),(128,78),(108,70),(96,84),(80,62),(66,82),(50,66),(38,80),(24,76)],fill=(240,247,255));d.polygon([(75,0),(128,78),(108,70),(96,60)],fill=(212,226,248));d.rectangle((6,92,144,99),fill=(240,247,255),outline=(160,188,232))
    d.ellipse((52,104,98,150),fill=(92,56,38),outline=(48,28,20));d.ellipse((56,108,94,146),fill=(252,246,226),outline=(196,150,70),width=2)
    for k in range(12): a=k*math.pi/6;d.line((75+15*math.sin(a),127-15*math.cos(a),75+17*math.sin(a),127-17*math.cos(a)),fill=(70,50,40))
    d.line((75,127,75,114),fill=(40,30,30),width=2);d.line((75,127,84,132),fill=(40,30,30),width=2)
    for y in(170,214): i.alpha_composite(shutwin((170,44,48),20,24),(52,y))
    d.rectangle((58,258,92,299),fill=(96,58,38),outline=(48,28,20));i.paste(plank(26,37,(166,104,60)),(62,262));d.line((75,0,75,-1));return i
put(tower(),60.5,38,2,(59,36,3,2))
def flag(c1=(214,38,48)):
    i=Image.new('RGBA',(34,84));d=ImageDraw.Draw(i);d.rectangle((2,2,5,83),fill=(150,104,68),outline=(70,44,32));d.rectangle((6,5,31,30),fill=c1,outline=(140,20,30));d.rectangle((16,9,21,26),fill=(255,255,255));d.rectangle((10,15,27,20),fill=(255,255,255));return i
for x,y in((45.5,85.6),(55,85.6),(47,29.4-2.2),(53.6,27.2)): put(flag(),x,y,1,(int(x)-0,int(y)-1,1,1)) if y>30 else None
def fence(x0,x1,y):
    d=ImageDraw.Draw(ground);X0,X1,Y=int(x0*T),int(x1*T),int(y*T)
    for q in(14,6): d.rectangle((X0,Y-q-3,X1,Y-q),fill=(134,86,54),outline=(66,40,28))
    for x in range(X0,X1+1,24): d.rectangle((x,Y-22,x+5,Y),fill=(118,74,46),outline=(60,36,26));d.rectangle((x-1,Y-24,x+6,Y-20),fill=(244,250,255))
    coll[int(y)-1,int(x0):int(math.ceil(x1))]=True;busy[int(y)-2:int(y)+1,int(x0):int(math.ceil(x1))+1]=True
fence(29,34,33);fence(66,71,33);fence(64.5,69,87);fence(55,59,81)
# ---------- cable car ----------
cd=ImageDraw.Draw(above)
def gond(x,y):
    i=Image.new('RGBA',(46,52));d=ImageDraw.Draw(i);d.line((23,0,23,18),fill=(60,64,80),width=3);d.rounded_rectangle((3,16,42,48),6,fill=(206,44,50),outline=(110,20,28));d.rectangle((8,22,37,34),fill=(190,224,250),outline=(110,20,28));d.line((22,22,22,34),fill=(110,20,28));d.rectangle((6,14,39,18),fill=(244,250,255));above.alpha_composite(i,(int(x-23),int(y)))
c0=(38.5*T,14.6*T);c1=(71*T,2.4*T)
for o in(0,9): cd.line((c0[0],c0[1]-22+o,c1[0],c1[1]+o),fill=(62,68,92),width=2)
for f in(.28,.62,.86): gond(c0[0]+(c1[0]-c0[0])*f,c0[1]-22+(c1[1]-c0[1]+22)*f)
stn=Image.new('RGBA',(120,120));q=ImageDraw.Draw(stn);stn.alpha_composite(stone(92,46),(14,74));stn.alpha_composite(timber(92,34),(14,42));q.polygon([(60,4),(118,46),(2,46)],fill=(112,70,52),outline=(52,30,22));q.polygon([(60,4),(106,37),(84,32),(70,40),(52,28),(36,40),(16,36)],fill=(240,247,255));q.rectangle((44,74,76,119),fill=(60,44,48));stn.alpha_composite(signboard('CABLE CAR',8,snow=False),(24,52))
put(stn,38.6,17.4,1,(37,15,4,2))
# ---------- extra cabins, props ----------
CA=D(42,70,312,368);CBn=D(318,68,512,360);CC=D(540,70,775,420);CD=D(70,385,274,668);CE=D(306,385,546,665);SH=D(574,460,736,648)
def cabin(sp,cx,by,sx,sw): put(sp,cx,by,2,(sx,int(by)-3,sw,3))
cabin(CBn,19.6,30.6,17,5);cabin(CD,81.2,32.2,79,5);cabin(CE,57.6,41-6.3,55,6) if False else None
cabin(SH,20.3,60.4,18,5);cabin(CA,20.2,72.3,17,6);cabin(CC,80.3,73.6,77,6)
put(D(825,45,880,108),39.7,34,1,(39,33,2,1));put(D(900,45,955,108),37,26.4,1,(36,25,2,1))
put(D(778,655,884,702),79.6,52,1,(78,51,3,1));put(D(778,733,884,780),19.5,50.6,1,(18,49,3,1))
sm=D(893,845,930,887);sm2=D(931,845,968,887)
for s,x,y in((sm,45.2,60),(sm2,55.6,84),(sm,37.5,51),(sm2,62.3,51),(sm,60,80.5),(sm2,42,80.5)):
    if not coll[int(y)-1,int(x)]: put(s,x,y,1,(int(x),int(y)-1,1,1))
for n,(x,y) in enumerate(((44.5,31.5),(55.5,31.5),(39,28-.6),(61,27.4),(45,57),(56.4,56))): put(D(*((1058,160,1148,296),(1405,160,1493,296),(1290,150,1380,296),(1520,160,1610,296))[n%4]),x,y,1,(int(x-.5),int(y)-1,2 if x%1==0 else 1,1))
SG={}
def post(txt,x,y,size=11):
    s=signboard(txt,size);i=Image.new('RGBA',(s.width,s.height+20));d=ImageDraw.Draw(i);d.rectangle((s.width//2-3,s.height-4,s.width//2+3,s.height+19),fill=(104,64,44),outline=(48,28,20));i.alpha_composite(s,(0,0));put(i,x,y,.6,(int(x),int(y)-1,1,1))
post('CAMPFIRE',28.5,80.6);post('FROZEN LAKE',66.5,52.4);post("HABIBI'S CORNER",66,79.9);post('< GAMES   CINEMA >',50.5,56.6);post('< CAFE   HALL   HOME >',45.6,33.4,10) if False else None
# ---------- gifts ----------
GIFTS=[(17.5,33.4,(785,620,803,655),1),(80.5,60.6,(1000,0,0,0),2),(78.5,70.6,None,3),(56.6,25.9,None,4)]
gf=[D(893,660,925,693),D(845,575,877,610),D(893,735,925,768) if False else D(785,570,818,600),D(845,620,883,655)]
GP=[(21.6,52.6),(80,56),(77.6,83.4)]
for s,(x,y) in zip(gf,GP): furn(s,x,y,False);busy[int(y)-2:int(y)+2,int(x)-2:int(x)+3]=True
post("ESHAN'S CHALET >",56.2,33.7,10)
# ---------- forest ----------
def pine(h,seed):
    r=random.Random(seed);w=int(h*.62);i=Image.new('RGBA',(w+6,h));d=ImageDraw.Draw(i);c=(w+6)//2;g=r.choice([(38,84,74),(44,94,70),(34,76,80)])
    d.ellipse((c-w//3,h-12,c+w//3,h-1),fill=(40,50,110,60));d.rectangle((c-3,h-14,c+3,h-4),fill=(96,60,42),outline=(52,30,22));n=4
    for k in range(n-1,-1,-1):
        y0=int(h*.02+k*h*.19);y1=y0+int(h*.36);hw=int(w*(.2+.3*(k+1)/n));pts=[(c,y0),(c+hw,y1)]
        for q in range(6): pts.append((c+hw-int((q+1)*2*hw/7),y1-(5 if q%2==0 else 0)))
        pts.append((c-hw,y1));d.polygon(pts,fill=tuple(int(v*(.8+.07*(n-k))) for v in g),outline=(20,42,48))
        d.polygon([(c,y0),(c+int(hw*.62),y0+int((y1-y0)*.62)),(c+int(hw*.25),y0+int((y1-y0)*.5)),(c,y0+int((y1-y0)*.72)),(c-int(hw*.3),y0+int((y1-y0)*.5)),(c-int(hw*.7),y0+int((y1-y0)*.7))],fill=(240,247,255))
        d.line((c+int(hw*.25),y0+int((y1-y0)*.5),c,y0+int((y1-y0)*.72)),fill=(176,202,240))
    return i
PINES=[pine(h,k) for k,h in enumerate((74,84,92,100,80,96))]
big1=t(wt,0,20,3,3,True) if False else None
TR=[t(wt,c,r,w,h,True) for c,r,w,h in((0,8.6,3,2.4),(3,8.6,3,2.4),(6,8.6,3,2.4),(9,8.6,3,2.4),(3,19.3,3,2.7),(9,19.3,3,2.7),(0,19.6,3,2.4),(6,19.6,3,2.4),(0,22.3,3,2.7),(6,22.3,3,2.7),(3.6,22,2,2),(9.6,22,2,2))]+[D(1322,68,1382,146)]*4+[D(1058,160,1148,296)]*2
BU=[t(wt,c,24,1,1,True) for c in(3,4,5,9,10,11)]+[t(wt,c,25,1,1,True) for c in(0,3,4,5,6,9,10,11)]+[t(wt,3,13,1,1,True),t(wt,5,13,1,1,True),t(wt,9,13,1,1,True)]
lakeT=lake.reshape(H,T,W,T).mean((1,3))>.05
near=pathT.copy()
for d in((1,0),(-1,0),(0,1),(0,-1),(2,0)): near|=shift(pathT,*d)
pts=[]
c=[(i,j) for j in range(H) for i in range(W) if land[j,i] and not near[j,i] and not lakeT[j,i]];random.shuffle(c)
isleT=dist.reshape(H,T,W,T).mean((1,3))
def free(i,j,r=1): return not busy[max(0,j-2):j+1,max(0,i-1):i+2].any()
for i,j in c:
    e=isleT[j,i];edgey=e>-7 or e>0
    if len(pts)>250: break
    if not free(i,j): continue
    mind=2.3 if edgey else 3.4
    if any(math.hypot(i-a,(j-b)*1.1)<mind for a,b in pts): continue
    pts.append((i,j))
for i,j in sorted(pts,key=lambda p:p[1]):
    sp=random.choice(PINES) if random.random()<.72 else random.choice(TR);put(sp,i+.5+random.uniform(-.15,.15),j+1,.9,(i,j,1,1))
for j in range(12,24):
    for i in range(1,W-1):
        if scen[j,i] and not busy[j,i] and random.random()<.30 and not(30<i<44 and j>14): sp=random.choice(PINES);above.alpha_composite(sp,(int((i+.5)*T-sp.width/2),int((j+1)*T-sp.height)))
r2=0
for i,j in c:
    if r2>150: break
    if coll[j,i] or busy[j,i] : continue
    furn(random.choice(BU),i+.5,j+1,False);busy[j,i]=True;r2+=1
# ---------- string lights (animated) ----------
def string(x0,y0,n,col): anims.append(('L'+col,x0,y0,n))
string(41,38.3,18,'rg') if False else None
for x0,y in((40,43),(55,43),(40,53.4),(55,53.4)): pass
for (x0,x1,y) in((40,46,42.2),(54,60,42.2),(46,54,37),(46,54,80),(47,53,91)):
    for x in(x0,x1):
        if y!=91:
            p=Image.new('RGBA',(8,76));d=ImageDraw.Draw(p);d.rectangle((2,0,5,75),fill=(150,162,184),outline=(74,84,110));d.rectangle((0,68,7,75),fill=(74,84,110));put(p,x,y+2,.8,(int(x) if x==x0 else int(x)-1,int(y+2)-1,1,1) if False else None)
    string(x0,y-.35,x1-x0,'rg' if y in(42.2,80,91) else 'y')

exec(open('./export.py').read())

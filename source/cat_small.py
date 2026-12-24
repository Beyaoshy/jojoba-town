src=open('characters.py').read().split("a=sheet(")[0]
exec(src)
P=dict(o=H('f0953f'),d=H('c96a24'),c=H('fff6e8'),p=H('f08a94'),k=H('1b1420'),w=H('ffffff'),r=H('c22b3a'),g=H('f6c945'))
def put(rows,x0,y0):
    im=Image.new('RGBA',(32,32));q=im.load()
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            if ch in P:q[x0+i,y0+j]=P[ch]
    return im
F=["o.......o....",
   "po.....op....",
   "ooodododoo...",
   "ooooooooo....",
   "owkoookwo..c.",
   "okkoookko..o.",
   "oocoproco..o.".replace('r','c'),
   ".occcccoo..o.",
   ".rrrgrrr..oo.",
   ".ooccoooooo..",
   ".ooccooo.....",
   ".ooccooo.....",]
F[1]="oo.....oo....";F[2]="opodododpo..."[:9]+"....";F[2]="oododooo....."
F=["o.....o....",
   "oo...oo....",
   "opododpo...",
   "ooodooo....",]
F=["o.......o....",
   "oo.....oo....",
   "opo.d.opo....",
   "ooododooo....",
   "ooooooooo..c.",
   "owkoookwo..o.",
   "okkcpckko..o.",
   "ooccccc oo.o.".replace(' ','')+".",
   ".rrrgrrr..oo.",
   ".ooccccoooo..",
   ".oocccoo.....",]
FL=[".oo...oo.....",".cc...cc....."]
B=["o.......o....",
   "oo.....oo....",
   "ooo.d.ooo....",
   "ooododooo....",
   "ooododooo..c.",
   "ooooooooo..o.",
   "ooooooooo..o.",
   ".ooooooo...o.",
   ".rrrrrrr..oo.",
   ".oodddooooo..",
   ".ooooooo.....",]
def fr(rows,f):
    b=0 if f==1 else 1
    r=[x.ljust(13,'.')[:13] for x in rows]
    if f==0: legs=[".cc...oo.....","......cc....."]
    elif f==2: legs=[".oo...cc.....",".cc.........."]
    else: legs=FL
    im=put(r,11,17+b); im.alpha_composite(put(legs,11,28 )) 
    return outline(im)
S=["..o...o.........",
   "..oo.oo.......c.",
   "..pooop.......o.",
   ".oodoodo......o.",
   ".ooooooo......o.",
   "owkooood.....oo.",
   "pkkooooo.....o..",
   "cccoooorooooooo.",
   ".ccooorrodododo.",
   "...rrrgooooooo..",
   "....oooooooooo..",
   "....occcccccoo.."]
def lf(f):
    b=0 if f==1 else 1
    L={1:["....oo.....oo...","....cc.....cc..."],0:["...oo.oo..oo.oo.","...cc.cc..cc.cc."],2:[".....ooo..ooo...",".....ccc..ccc..."]}[f]
    im=put(S,8,16+b); im.alpha_composite(put(L,8,28)); return outline(im)
m=sheet(lambda f:fr(F,f),lf,lambda f:fr(B,f),'cat-small.png')
bb=m.crop((32,0,64,32)).getbbox(); e=Image.open('eshan-host.png'); print('cat h',bb[3]-bb[1],'bottom',bb[3],'you h',(lambda z:z[3]-z[1])(e.crop((32,0,64,32)).getbbox()))
p=Image.new('RGBA',(200,128),(166,110,64,255)); p.alpha_composite(m,(0,0)); p.alpha_composite(e.crop((32,0,64,32)),(110,20)); p.alpha_composite(m.crop((32,0,64,32)),(132,20)); p.alpha_composite(e.crop((32,32,64,64)),(110,70)); p.alpha_composite(m.crop((32,32,64,64)),(136,70)); p.resize((1200,768),0).save('prevcat.png')

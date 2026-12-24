import re
src=open('characters.py').read().split("a=sheet(")[0]
exec(src)
C.update(o=H('f0953f'),od=H('c96a24'),ol=H('ffc07a'),cw=H('fff6e8'),cwd=H('e6d3bd'),pk=H('f08a94'),gr=H('5fc65a'))
def cfront(f,bk=False):
    s=S(); b=0 if f==1 else 1
    # tail, swaying
    t={0:0,1:1,2:2}[f]
    s.r(22,22,24,24,'o'); s.r(24+t//2,17,25+t//2,23,'o'); s.r(24+t//2,15,25+t//2,17,'cw'); s.r(24+t//2,20,25+t//2,20,'od')
    s.r(10,20+b,21,28,'o'); s.r(11,27,20,28,'o')
    for n,(a,c) in enumerate(((10,13),(18,21))):
        u=1 if (f==0 and n==0) or (f==2 and n==1) else 0
        s.r(a,27,c,28-u,'o'); s.r(a,29-u,c,30-u,'cw')
    # ears
    for x,d in((7,1),(24,-1)):
        for i in range(5): s.r(min(x,x+d*i),7+b+i,max(x,x+d*i),7+b+i,'o')
        if not bk: s.d([(x+d,9+b),(x+d,10+b),(x+2*d,10+b),(x+d,11+b),(x+2*d,11+b)],'pk')
    s.r(8,11+b,23,18+b,'o'); s.r(7,12+b,24,17+b,'o'); s.r(10,19+b,21,19+b,'o')
    s.r(15,10+b,16,13+b,'od'); s.r(12,10+b,12,12+b,'od'); s.r(19,10+b,19,12+b,'od'); s.r(11,11+b,20,11+b,'o'); s.r(12,11+b,12,12+b,'od'); s.r(19,11+b,19,12+b,'od'); s.r(15,11+b,16,12+b,'od')
    if bk:
        s.r(14,22,17,22,'od'); s.r(13,24,18,24,'od'); s.r(14,26,17,26,'od'); s.r(10,20+b,21,20+b,'r')
        s.r(15,20,17,26,'o') if False else None
    else:
        s.r(12,16+b,19,19+b,'cw'); s.r(13,22,18,27,'cw')
        for x in(9,19): s.r(x+1,13+b,x+2,16+b,'k'); s.r(x,14+b,x+3,15+b,'k'); s.d([(x+1,14+b)],'w')
        s.r(15,16+b,16,16+b,'pk'); s.d([(14,18+b),(17,18+b)],'mo'); s.r(15,17+b,16,17+b,'mo')
        s.d([(7,16+b),(8,17+b),(24,16+b),(23,17+b)],'cw')
        s.r(10,20+b,21,21,'r'); s.r(15,21,16,22,'g')
    return outline(s.i)
def cleft(f):
    s=S(); b=0 if f==1 else 1
    o={0:(-1,1),1:(0,0),2:(1,-1)}[f]
    t=1 if f==1 else 0
    s.r(26,19,28,21,'o'); s.r(27,12+t,28,20,'o'); s.r(26,10+t,28,12+t,'cw'); s.r(27,15,28,15,'od'); s.r(27,18,28,18,'od')
    for i,x in enumerate((13,16,22,25)):
        e=o[i%2]; s.r(x+e,25,x+e+1,28,'od' if i%2 else 'o'); s.r(x+e-1,29,x+e+1,30,'cw')
    s.r(13,19+b,27,25,'o'); s.r(14,25,25,26,'cw')
    for x in(18,21,24): s.r(x,19+b,x,22,'od')
    for x in(8,15):
        for i in range(4): s.r(x-(i//2),7+b+i,x+1+(i+1)//2,7+b+i,'o')
    s.d([(8,9+b),(8,10+b),(16,9+b),(16,10+b)],'pk')
    s.r(5,11+b,18,18+b,'o'); s.r(4,13+b,18,17+b,'o'); s.r(7,19+b,16,19+b,'o'); s.r(12,11+b,12,12+b,'od'); s.r(15,14+b,18,14+b,'od'); s.r(16,16+b,18,16+b,'od')
    s.r(4,16+b,9,18+b,'cw'); s.r(3,15+b,4,15+b,'pk'); s.r(5,17+b,7,17+b,'mo')
    s.r(8,12+b,9,15+b,'k'); s.r(7,13+b,10,14+b,'k'); s.d([(8,13+b)],'w'); s.d([(11,17+b),(12,16+b),(12,18+b)],'cw')
    s.r(10,20+b,16,21+b,'r'); s.r(11,22,12,22+b,'g')
    return outline(s.i)
m=sheet(cfront,cleft,lambda f:cfront(f,True),'cat.png')
p=Image.new('RGBA',(300,128),(214,226,246,255)); p.alpha_composite(m,(0,0)); p.alpha_composite(m.crop((32,0,64,64)).resize((32,64)),(130,20)); p.alpha_composite(Image.open('eshan-host.png').crop((0,0,96,128)),(180,0)); p.resize((1200,512),0).save('prevcat.png')

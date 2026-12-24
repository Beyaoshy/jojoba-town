def qaleen(w,h):
    """Persian medallion carpet, drawn as one quarter and mirrored"""
    W2,H2=w//2,h//2;q=Image.new('RGBA',(W2,H2));d=ImageDraw.Draw(q)
    cr,nv,iv,gd,tl,rs=(134,24,38),(26,34,78),(240,226,190),(214,164,72),(44,116,112),(206,92,84)
    d.rectangle((0,0,W2,H2),fill=nv)
    for k,c in((0,gd),(2,cr),(5,iv),(7,nv)): d.rectangle((k,k,W2,H2),fill=c)
    B=24
    def flower(x,y,c1,c2,r=4):
        for a in range(0,360,60): d.ellipse((x+r*math.cos(math.radians(a))-1.6,y+r*math.sin(math.radians(a))-1.6,x+r*math.cos(math.radians(a))+1.6,y+r*math.sin(math.radians(a))+1.6),fill=c1)
        d.ellipse((x-1.6,y-1.6,x+1.6,y+1.6),fill=c2)
    def leaf(x,y,a,c,l=6):
        ca,sa=math.cos(a),math.sin(a);d.polygon([(x,y),(x+l*.5*ca-2*sa,y+l*.5*sa+2*ca),(x+l*ca,y+l*sa),(x+l*.5*ca+2*sa,y+l*.5*sa-2*ca)],fill=c)
    # main border: running vine with rosettes
    for x in range(8,W2): d.point((x,15+int(round(3*math.sin((W2-x)/22*2*math.pi)))),fill=gd)
    for y in range(8,H2): d.point((15+int(round(3*math.sin((H2-y)/22*2*math.pi))),y),fill=gd)
    n=0
    for x in range(W2,18,-22): flower(x,15,(rs,iv)[n%2],gd);leaf(x-9,17,2.4,tl);leaf(x-11,13,-.7,tl);n+=1
    n=1
    for y in range(H2,18,-22): flower(15,y,(rs,iv)[n%2],gd);leaf(17,y-9,.8,tl);leaf(13,y-11,3.9,tl);n+=1
    flower(15,15,iv,rs,5)
    for k,c in((B-1,gd),(B+1,iv),(B+4,cr),(B+6,gd)): d.rectangle((k,k,W2,H2),fill=c)
    for x in range(B+3,W2,6): d.point((x,B+2),fill=nv)
    for y in range(B+3,H2,6): d.point((B+2,y),fill=nv)
    F=B+7;d.rectangle((F,F,W2,H2),fill=cr)
    # field: scrolling arabesque and small blooms
    r=random.Random(5)
    for k in range(5):
        x0=F+14+k*27;y0=F+16+(k%2)*22
        for a in range(0,560,5):
            rr=2+a/48;x=x0+rr*math.cos(math.radians(a+k*70));y=y0+rr*math.sin(math.radians(a+k*70));d.point((x,y),fill=(196,120,62))
        flower(x0,y0,(iv,rs,gd)[k%3],nv,3)
        for a in(.5,2.2,3.9,5.4): leaf(x0+11*math.cos(a),y0+11*math.sin(a),a,(tl,(92,134,84))[k%2],6)
    for x in range(F+8,W2,13):
        for y in range(F+7,H2,13):
            if (x*7+y*3)%5<2: d.point([(x-1,y),(x+1,y),(x,y-1),(x,y+1)],fill=iv);d.point((x,y),fill=gd)
    # corner spandrel
    for R,c in((46,gd),(43,nv)):
        pts=[(F,F)]
        for a in range(0,91,3): rr=R*(1+.09*math.cos(math.radians(a*8)));pts.append((F+rr*math.cos(math.radians(a))*1.15,F+rr*math.sin(math.radians(a))))
        d.polygon(pts,fill=c)
    for a in(12,45,78): x,y=F+28*math.cos(math.radians(a)),F+25*math.sin(math.radians(a));flower(x,y,rs,iv,4);leaf(x-6,y-6,.8,tl,5)
    flower(F+10,F+9,gd,rs,4)
    # central medallion with pendants
    cx,cy=W2,H2
    d.polygon([(cx-88,cy),(cx-76,cy-8),(cx-64,cy),(cx-76,cy+8)],fill=gd);d.polygon([(cx-85,cy),(cx-76,cy-6),(cx-67,cy)],fill=nv)
    for R,c,l in((66,gd,.07),(63,nv,.07),(52,iv,.08),(49,(168,40,48),.08),(34,gd,.1),(31,tl,.1),(18,iv,.12),(15,cr,.12)):
        pts=[(cx,cy)]
        for a in range(180,271,2): rr=R*(1+l*math.cos(math.radians(a*16)));pts.append((cx+rr*math.cos(math.radians(a)),cy+rr*math.sin(math.radians(a))*.92))
        d.polygon(pts,fill=c)
    for R,st,c1 in((57,22.5,rs),(41,30,iv),(24,45,gd)):
        a=180
        while a<=270: x,y=cx+R*math.cos(math.radians(a)),cy+R*.92*math.sin(math.radians(a));flower(x,y,c1,nv if c1!=rs else iv,2.6);a+=st
    flower(cx,cy,gd,iv,5)
    o=Image.new('RGBA',(w+16,h));L=q;o.paste(L,(8,0));o.paste(L.transpose(0),(8+W2,0));bt=o.crop((0,0,w+16,H2)).transpose(1);o.paste(bt,(0,H2))
    dd=ImageDraw.Draw(o)
    for y in range(1,h,3): dd.line((0,y,7,y),fill=(238,226,196));dd.line((w+8,y,w+15,y),fill=(238,226,196))
    return o
def truckart(w,h=12):
    i=Image.new('RGBA',(w,h),(190,30,48,255));d=ImageDraw.Draw(i);C=[(250,196,40),(30,140,120),(240,110,40),(60,90,190)]
    for n,x in enumerate(range(0,w,14)):
        d.polygon([(x,h//2),(x+6,1),(x+12,h//2),(x+6,h-2)],fill=C[n%4]);d.ellipse((x+4,h//2-2,x+8,h//2+2),fill=(255,250,236));d.point((x+13,h//2),fill=(255,255,255))
    d.line((0,0,w,0),fill=(255,214,90));d.line((0,h-1,w,h-1),fill=(255,214,90));return i
def jharokha():
    i=Image.new('RGBA',(48,54));d=ImageDraw.Draw(i);wd,lt=(98,56,34),(176,116,64)
    def arch(m,c):
        x0,x1,y1=m,47-m,49-m;pts=[(x0,y1),(x0,22)]
        for k in range(9): t0=k/8;pts.append((x0+(24-x0)*t0,22-(18-m)*math.sin(t0*math.pi/2)**.8-(1.5 if k%2 else 0)))
        for k in range(8,-1,-1): t0=k/8;pts.append((x1-(x1-24)*t0,22-(18-m)*math.sin(t0*math.pi/2)**.8-(1.5 if k%2 else 0)))
        pts.append((x1,y1));d.polygon(pts,fill=c)
    d.rectangle((0,0,47,49),fill=wd);arch(3,lt);arch(6,(34,46,104))
    d.polygon([(7,42),(15,24),(21,34),(29,19),(40,36),(40,42)],fill=(210,224,250));d.polygon([(29,19),(33,25),(26,26)],fill=(255,255,255))
    for a in((12,18),(20,13),(34,15),(37,24)): d.point(a,fill=(255,250,220))
    d.ellipse((13,13,17,17),fill=(255,240,190))
    for x in range(7,42,5): d.line((x,36,x+5,42),fill=lt);d.line((x+5,36,x,42),fill=lt)
    d.rectangle((6,35,41,36),fill=lt)
    for c in((3,3),(41,3)): d.ellipse((c[0],c[1],c[0]+4,c[1]+4),fill=(222,170,80))
    d.rectangle((0,45,47,53),fill=lt,outline=wd)
    for x in range(4,46,6): d.ellipse((x-1,47,x+2,50),fill=(214,60,56))
    return i
def rabab():
    i=Image.new('RGBA',(26,62));d=ImageDraw.Draw(i);w1,w2,o=(150,82,40),(96,50,28),(48,26,18)
    d.rectangle((11,8,15,34),fill=w2,outline=o);d.polygon([(9,0),(17,0),(15,9),(11,9)],fill=w1,outline=o)
    for y in(3,6): d.line((6,y,9,y),fill=(230,200,140));d.line((17,y,20,y),fill=(230,200,140))
    d.polygon([(9,30),(17,30),(19,38),(16,43),(22,50),(19,59),(13,61),(7,59),(4,50),(10,43),(7,38)],fill=w1,outline=o);d.ellipse((6,45,20,59),fill=(236,216,176),outline=o)
    for x in(12,13,14): d.line((x,8,x,54),fill=(246,236,206))
    d.rectangle((10,53,16,55),fill=w2)
    for a in((11,33),(15,33),(11,36),(15,36)): d.point(a,fill=(255,240,200))
    for x,c in((8,(210,40,60)),(18,(250,190,40))): d.line((x,38,x,44),fill=c)
    return i
def chakra():
    i=Image.new('RGBA',(40,40));d=ImageDraw.Draw(i)
    for R,c in((19,(120,20,34)),(17,(250,196,40)),(14,(30,130,120)),(9,(214,48,60)),(5,(255,246,220)),(2,(60,90,190))): d.ellipse((20-R,20-R,20+R,20+R),fill=c)
    for a in range(0,360,30):
        x,y=20+11.5*math.cos(math.radians(a)),20+11.5*math.sin(math.radians(a));d.ellipse((x-2,y-2,x+2,y+2),fill=(255,250,236) if a%60 else (240,120,40))
    for a in range(15,360,30): x,y=20+7*math.cos(math.radians(a)),20+7*math.sin(math.radians(a));d.point((x,y),fill=(255,230,120))
    return i
def fanoos():
    i=Image.new('RGBA',(28,60));d=ImageDraw.Draw(i);b,k=(214,160,64),(110,70,26)
    d.ellipse((4,52,24,59),fill=k);d.rectangle((12,40,16,55),fill=b,outline=k);d.polygon([(14,0),(17,6),(11,6)],fill=b);d.polygon([(6,14),(14,5),(22,14)],fill=b,outline=k)
    d.polygon([(5,14),(23,14),(26,26),(21,38),(7,38),(2,26)],fill=b,outline=k)
    for x0,c in((5,(255,120,70)),(11,(255,226,120)),(18,(90,200,170))): d.polygon([(x0,17),(x0+5,17),(x0+5,34),(x0,34)],fill=c)
    d.line((3,26,25,26),fill=k);d.rectangle((7,37,21,41),fill=b,outline=k);return i
def peerhi(c1,c2):
    i=Image.new('RGBA',(40,50));d=ImageDraw.Draw(i);L=[(200,40,44),(30,26,30),(244,190,50)]
    for x in(2,33):
        for y in range(0,46,3): d.rectangle((x,y,x+4,y+2),fill=L[(y//3)%3])
        d.ellipse((x-1,-1,x+5,5),fill=L[2])
    d.rectangle((6,5,33,8),fill=L[0]);d.rectangle((6,20,33,23),fill=L[0])
    for x in range(9,33,5): 
        for y in range(9,20,3): d.rectangle((x,y,x+1,y+2),fill=L[(y//3+x)%3])
    d.rectangle((3,26,36,41),fill=c1,outline=(50,24,20))
    for y in range(28,41,4):
        for x in range(5+(y//4%2)*4,35,8): d.polygon([(x,y),(x+2,y-2),(x+4,y),(x+2,y+2)],fill=c2)
    for x in(3,33):
        for y in range(41,50,3): d.rectangle((x,y,x+3,y+2),fill=L[(y//3)%3])
    return i
def takia(c1,c2,c3):
    i=Image.new('RGBA',(44,24));d=ImageDraw.Draw(i);d.rounded_rectangle((3,3,40,21),7,fill=c1,outline=(50,20,26))
    for x in(9,34): d.line((x,4,x,20),fill=c2,width=2)
    for x in(16,22,28): d.polygon([(x-3,12),(x,7),(x+3,12),(x,17)],fill=c3);d.point((x,12),fill=(255,255,255))
    for x in(0,41): d.line((x,9,x,16),fill=c2,width=2)
    return i
def samovar():
    i=Image.new('RGBA',(56,74));d=ImageDraw.Draw(i);w1,o=(120,66,36),(56,30,20);b,k,hl=(218,164,66),(112,70,24),(255,228,150)
    d.rectangle((2,46,53,54),fill=w1,outline=o);d.rectangle((4,54,51,66),fill=(98,52,30),outline=o)
    for x in range(8,50,8): d.polygon([(x,60),(x+3,56),(x+6,60),(x+3,64)],fill=(196,130,70))
    for x in(4,47): d.rectangle((x,66,x+4,73),fill=o)
    d.rectangle((16,41,34,46),fill=k);d.polygon([(15,20),(35,20),(32,40),(18,40)],fill=b,outline=k);d.ellipse((13,14,37,25),fill=b,outline=k);d.rectangle((22,6,28,15),fill=b,outline=k);d.ellipse((20,0,30,9),fill=(236,240,248),outline=(70,110,170));d.arc((8,20,18,34),90,270,fill=k,width=2);d.arc((32,20,42,34),270,90,fill=k,width=2);d.line((20,21,22,37),fill=hl,width=2);d.rectangle((24,33,27,38),fill=k)
    for x in(40,47): d.polygon([(x,40),(x+5,40),(x+4,46),(x+1,46)],fill=(250,248,240),outline=(60,110,170));d.line((x+1,41,x+4,41),fill=(178,104,50))
    d.line((7,30,7,46),fill=(190,190,200));d.rectangle((8,30,19,37),fill=(1,96,48));d.rectangle((8,30,10,37),fill=(255,255,255));d.point([(14,32),(13,33),(14,35),(15,35)],fill=(255,255,255))
    return i
def ajrak(w,h):
    i=Image.new('RGBA',(w,h),(118,26,36,255));d=ImageDraw.Draw(i)
    for y in range(0,h,10):
        for x in range((y//10%2)*5,w,10): d.ellipse((x+1,y+1,x+8,y+8),fill=(28,40,92));d.polygon([(x+2,y+5),(x+5,y+2),(x+8,y+5),(x+5,y+8)],fill=(236,226,200));d.point((x+5,y+5),fill=(118,26,36))
    d.rectangle((0,0,w-1,h-1),outline=(28,40,92),width=3);d.rectangle((3,3,w-4,h-4),outline=(236,226,200));return i
def dish(kind):
    i=Image.new('RGBA',(38,30));d=ImageDraw.Draw(i);r=random.Random(kind)
    if kind=='biryani':
        d.ellipse((0,4,37,28),fill=(222,226,236),outline=(110,120,150));d.ellipse((4,3,33,23),fill=(236,176,66))
        for k in range(46):
            a,q=r.random()*6.28,r.random()**.5;x,y=18+13*q*math.cos(a),13+9*q*math.sin(a);d.line((x,y,x+2,y),fill=r.choice([(255,240,196),(250,206,96),(230,120,40),(255,250,226)]))
        for x,y in((12,10),(22,9),(18,15)): d.ellipse((x,y,x+6,y+4),fill=(142,70,34),outline=(90,40,22))
        for x,y in((10,16),(26,14),(20,6)): d.line((x,y,x+2,y-1),fill=(60,150,60))
    elif kind=='karahi':
        d.ellipse((4,4,33,27),fill=(44,44,52),outline=(20,20,26));d.ellipse((0,11,6,18),outline=(44,44,52),width=2);d.ellipse((31,11,37,18),outline=(44,44,52),width=2);d.ellipse((7,6,30,22),fill=(186,62,26))
        for x,y in((11,9),(19,8),(15,14),(22,14)): d.ellipse((x,y,x+6,y+5),fill=(150,84,42),outline=(104,48,24))
        for x,y in((13,8),(24,11),(18,18)): d.line((x,y,x+3,y+1),fill=(70,160,60))
    else:
        d.ellipse((2,8,35,28),fill=(150,96,48),outline=(84,50,26))
        for x,y in((4,8),(12,5),(17,9)): d.ellipse((x,y,x+17,y+13),fill=(238,204,142),outline=(180,124,66));[d.point((x+r.randint(4,13),y+r.randint(3,9)),fill=(176,110,54)) for _ in range(8)]
    return i

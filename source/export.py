out='./out/'
# extra animated tiles sheet
ani=Image.new('RGBA',(16*T,32*T));aid={};atiles=[];nx=[0]
def addtile(im):
    n=nx[0];ani.paste(im,((n%16)*T,(n//16)*T));nx[0]+=1;return n
def animtile(frames,dur):
    ids=[addtile(f) for f in frames]
    if len(ids)>1: atiles.append({'id':ids[0],'animation':[{'duration':dur,'tileid':q} for q in ids]})
    return ids[0]
# fire: 64x96 canvas, bottom centred
fc=[]
for f in fire:
    c0=Image.new('RGBA',(64,96));c0.alpha_composite(f,((64-f.width)//2,96-f.height-2));fc.append(c0)
FT=[[animtile([c0.crop((i*T,j*T,i*T+T,j*T+T)) for c0 in fc],160) for i in range(2)] for j in range(3)]
def bulbs(cols,phase):
    i=Image.new('RGBA',(T,T));d=ImageDraw.Draw(i)
    for q in range(33): y=8+int(5*math.sin(q/32*math.pi));d.point((min(q,31),y),fill=(52,60,74,255))
    for n,x in enumerate((5,16,27)):
        y=8+int(5*math.sin(x/32*math.pi))+2;c1=cols[(n+phase)%len(cols)];on=(n+phase)%2==0
        if on: d.ellipse((x-5,y-3,x+5,y+7),fill=(*c1,80))
        d.ellipse((x-2,y,x+2,y+5),fill=(*(c1 if on else tuple(int(v*.55) for v in c1)),255))
        if on: d.point((x,y+1),fill=(255,255,255,255))
    return i
LT={'rg':animtile([bulbs([(255,70,70),(90,230,110),(90,160,255)],p) for p in range(6)],500),'y':animtile([bulbs([(255,214,96),(255,190,70)],p) for p in range(2)],700)}
# snowfall: 64px tall repeating columns, 16 steps
def flakes(seed,f):
    r=random.Random(seed);i=Image.new('RGBA',(T,64));p=i.load()
    for k in range(3):
        x,y,sz=r.randrange(2,29),r.randrange(64),1+(k<2);sw=int(round(2*math.sin((f/16)*2*math.pi+k*2)))
        for a in range(sz+1):
            for b in range(sz+1): p[(x+sw+a)%T,(y+f*4+b)%64]=(255,255,255,235) if sz==2 else (240,248,255,210)
    return i
SNOW=[[animtile([flakes(sd,f).crop((0,q*T,T,q*T+T)) for f in range(16)],100) for q in(0,1)] for sd in range(4)]
# chimney smoke
def puff(f):
    i=Image.new('RGBA',(T,64));d=ImageDraw.Draw(i)
    for k in range(3):
        p=((f+k*4)%12)/12;y=62-p*60;x=15+4*math.sin(p*6);q=3+p*7;a=int(150*(1-p));l=Image.new('RGBA',(T,64));ImageDraw.Draw(l).ellipse((x-q,y-q,x+q,y+q),fill=(236,240,250,a));i.alpha_composite(l)
    return i
PF=[puff(f) for f in range(12)];SMK=[animtile([p.crop((0,q*T,T,q*T+T)) for p in PF],180) for q in(0,1)]
# dedupe slicing
class Atlas:
    def __init__(s): s.t=[];s.k={}
    def layer(s,im):
        a=np.asarray(im);d=[]
        for j in range(H):
            for i in range(W):
                b=a[j*T:j*T+T,i*T:i*T+T]
                if not b[...,3].any(): d.append(0);continue
                k=b.tobytes()
                if k not in s.k: s.k[k]=len(s.t);s.t.append(b)
                d.append(s.k[k]+1)
        return d
    def save(s,fn,cols=96):
        rows=-(-len(s.t)//cols);A=np.zeros((rows*T,cols*T,4),'u1')
        for n,b in enumerate(s.t): A[n//cols*T:n//cols*T+T,n%cols*T:n%cols*T+T]=b
        Image.fromarray(A).save(out+fn);return cols,rows
g=Atlas();o=Atlas()
Ld=[('ground/base',g.layer(ground))];Ab=[('above/things',o.layer(above))];Rf=[('roof-'+k,o.layer(r)) for k,r in roofs.items()]
gc=g.save('jojoba-ground.png');oc=o.save('jojoba-above.png')
ani.save(out+'jojoba-anim.png')
zone=Image.new('RGBA',(64,32));zd=ImageDraw.Draw(zone);zd.rectangle((0,0,31,31),fill=(255,150,80,255));zd.rectangle((32,0,63,31),fill=(255,40,100,255));zone.save(out+'jojoba-zones.png')
an.save(out+'jojoba-animals.png')
base=json.load(open('christmas-getaway/christmas-getaway.tmj'));anT=[x for x in base['tilesets'] if x['name']=='animals'][0]
fz=1;fa=3;fg=fa+512;fo=fg+gc[0]*gc[1];fn=fo+oc[0]*oc[1]
ts=lambda n,f,img,c,r,tiles:{'columns':c,'firstgid':f,'image':img,'imageheight':r*T,'imagewidth':c*T,'margin':0,'name':n,'spacing':0,'tilecount':c*r,'tileheight':T,'tilewidth':T,'tiles':tiles,'properties':[{'name':'tilesetCopyright','type':'string','value':'Based on assets by Julio (withjulio.com) and WorkAdventure (workadventu.re), modified for this WorkAdventure map'}]}
tilesets=[ts('zones',fz,'jojoba-zones.png',2,1,[{'id':1,'properties':[{'name':'collides','type':'bool','value':True}]}]),ts('anim',fa,'jojoba-anim.png',16,32,atiles),ts('ground',fg,'jojoba-ground.png',*gc,[]),ts('above',fo,'jojoba-above.png',*oc,[]),
 ts('animals',fn,'jojoba-animals.png',12,9,[x for x in anT.get('tiles',[]) if 'animation' in x])]
ln=[1]
def tl(name,data,visible=True):
    ln[0]+=1;return {'data':data,'height':H,'width':W,'id':ln[0],'name':name,'opacity':1,'type':'tilelayer','visible':visible,'x':0,'y':0}
E0=lambda:[0]*(W*H)
start=E0()
for i in(49,50): 
    for j in(94,95): start[j*W+i]=fz
cd=[(fz+1 if coll[j,i] else 0) for j in range(H) for i in range(W)]
# animated layers
A1=E0();A2=E0();A3=E0()
fireT=[]
for a in anims:
    if a[0]=='fire':
        x=int(round(a[1]));y=int(round(a[2]+2.15))-3;fireT.append((x,y))
        for j in range(3):
            for i in range(2):
                (A2 if j==0 else A1)[(y+j)*W+x+i]=fa+FT[j][i]
    elif a[0][0]=='I':
        for i in range(a[3]):
            if not A1[a[2]*W+a[1]+i]: A1[a[2]*W+a[1]+i]=fa+LT[a[0][1:]]
    else:
        _,x,y,n=a
        for i in range(int(n)): A3[int(round(y))*W+int(x)+i]=fa+LT[a[0][1:]]
# ducks, rabbits etc
ids=[x['id'] for x in anT['tiles'] if 'animation' in x];rr=random.Random(5);B=E0();cnt=0
for _ in range(4000):
    if cnt>=26: break
    i,j=rr.randrange(3,W-3),rr.randrange(3,H-3)
    if B[j*W+i]: continue
    onw=not(isl|cl|foam|MEADOW|(yy<20))[j*T:(j+1)*T,i*T:(i+1)*T].any() and isleT[j,i]<9 and not(44<i<60 and j>86)
    if onw: B[j*W+i]=fn+ids[rr.randrange(0,6) if len(ids)>8 else 0];cnt+=1
cnt=0
for _ in range(4000):
    if cnt>=16: break
    i,j=rr.randrange(3,W-3),rr.randrange(3,H-3)
    if land[j,i] and not coll[j,i] and not pathT[j,i] and not busy[j,i] and not lakeT[j,i]: B[j*W+i]=fn+ids[rr.randrange(7,len(ids))];cnt+=1
SF=E0();rs=random.Random(8)
for i in range(W):
    if rs.random()<.42: continue
    v=rs.randrange(4)
    for j in range(H): SF[j*W+i]=fa+SNOW[v][j%2]
for (x,y,w,h,dx) in INFO.values():
    for j in range(y-1,y+h):
        for i in range(x,x+w): SF[j*W+i]=0
RL={}
for k,(x,y,w,h,dx) in INFO.items():
    RL[k]=E0()
    for i in range(w): RL[k][(y+h-3)*W+x+i]=fa+LT['y' if k in('hall','cafe','office','team2','team4') else 'rg']
for k,(cx,cy) in zip(INFO,CHIM):
    i,j=int((cx-8)//T),int(cy//T)
    if k!='wc':
        for q in(0,1): RL[k][(j-2+q)*W+i]=fa+SMK[q]
objs=[];oid=[1]
def area(name,x,y,w,h,**p):
    oid[0]+=1;objs.append({'class':'area','type':'area','height':h*T,'width':w*T,'id':oid[0],'name':name,'rotation':0,'visible':True,'x':x*T,'y':y*T,'properties':[{'name':k,'type':'bool' if isinstance(v,bool) else 'float' if isinstance(v,float) else 'string','value':v} for k,v in p.items()]})
for k,(x,y,w,h) in AREAS.items(): area(k,x,y,w,h)
FIRE='https://wynner-hangout-47337.map-storage.workadventu.re/assets/sounds/eshan-town-fire-9f617503-4686-458d-8783-6bd4d26b1b46.mp3'
GU=['https://codenames.game/','https://garticphone.com/','https://skribbl.io/','https://smashkarts.io/'];GN=['Codenames','Gartic Phone','Skribbl','Smash Karts']
for n,(gx,gy,gw,gh) in enumerate(GT): area('game-%d'%(n+1),gx,gy,gw,gh,openTab=GU[n],openWebsiteTrigger='onaction',openWebsiteTriggerMessage='Press SPACE to play '+GN[n]+'. One person makes the room and shares the link in the chat.')
for n,(x,y) in enumerate(fireT): area('fire-%d'%(n+1),*((65,18,14,9) if 64<=x<80 and y<20 else (x-3,y-1,8,7)),playAudio=FIRE,audioLoop=True,audioVolume=0.4)
x,y,w,h,_=INFO['wc'];area('quiet-restroom',x,y+2,w,h-2,silent=True)
x,y,w,h,_=INFO['cinema'];area('screen',x+1,y+2,w-2,h-3,openWebsite='https://www.youtube.com/embed/KBlHSWJIN50?autoplay=1',openWebsiteTrigger='onaction',openWebsiteTriggerMessage='Press SPACE to start the film',openWebsitePolicy='autoplay; fullscreen; encrypted-media',openWebsiteWidth=55.0)
area('say-welcome',47,83,6,3);area('say-hunt',46,49,8,3);area('say-chalet',71,24,2,3)
for n,(x,y) in enumerate(GP): area('say-gift-%d'%(n+1),int(x)-1,int(y)-2,3,3)
off=lambda d,f:[v+f-1 if v else 0 for v in d]
Ld=[(n,off(d,fg)) for n,d in Ld];Ab=[(n,off(d,fo)) for n,d in Ab];Rf=[(n,off(d,fo)) for n,d in Rf]
layers=[tl('start',start),tl('collisions',cd)]+[tl(n,d) for n,d in Ld]+[tl('ground/animals',B),tl('ground/fire',A1),{'draworder':'topdown','id':900,'name':'floorLayer','objects':objs,'opacity':1,'type':'objectgroup','visible':True,'x':0,'y':0}]+[tl(n,d) for n,d in Ab]+[tl('above/fire',A2)]+[tl(n,d,False) for n,d in Rf]+[tl('roof-'+k+'-lights',d,False) for k,d in RL.items()]+[tl('above/lights',A3),tl('above/snow',SF)]
layers[0]['opacity']=1
m={'compressionlevel':-1,'width':W,'height':H,'infinite':False,'layers':layers,'nextlayerid':950,'nextobjectid':oid[0]+1,'orientation':'orthogonal','renderorder':'right-down','tiledversion':'1.10.2','tileheight':T,'tilewidth':T,'type':'map','version':'1.10','tilesets':tilesets,
 'properties':[{'name':'mapName','type':'string','value':'JOJOBA Town'},{'name':'mapDescription','type':'string','value':'A winter town to visit and play in'},{'name':'mapCopyright','type':'string','value':'JOJOBA Town. Based on Christmas Getaway by Julio (https://withjulio.com) for WorkAdventure (https://workadventu.re). License: CC-BY-SA 3.0'},{'name':'script','type':'string','value':'jojoba.js'}]}
json.dump(m,open(out+'jojoba-town.tmj','w'),separators=(',',':'))
SAY={'say-welcome':'Welcome to JOJOBA Town! I am Eshan, your host, and today you are on holiday. Follow the lane past the big tree, then up and right to my chalet. The fire is on.',
'say-chalet':'Khush amdeed! Welcome to my chalet. Sit by the fire, the chai is hot and the biryani is ready.',
'say-hunt':'GIFT HUNT: 3 presents, one for each guest, and each hides a letter. 1: by the wooden barn in the west. 2: out on the ice. 3: past the reindeer. Bring your letters to Eshan by the fire!',
'say-gift-1':'You found a present! Your letter is J. Take it to Eshan by the fire in his chalet.',
'say-gift-2':'You found a present! Your letter is O. Take it to Eshan by the fire in his chalet.',
'say-gift-3':'You found a present! Your letter is Y. Take it to Eshan by the fire in his chalet.'}
open(out+'jojoba.js','w').write('''// JOJOBA Town: roofs open while you are inside, and the village talks to you
const rooms=%s;
const say=%s;
WA.onInit().then(()=>{
  for(const r of rooms){
    const show=()=>{WA.room.showLayer(r);WA.room.showLayer(r+'-lights')},hide=()=>{WA.room.hideLayer(r);WA.room.hideLayer(r+'-lights')};
    show();WA.room.area.onEnter(r).subscribe(hide);WA.room.area.onLeave(r).subscribe(show);
  }
  for(const k in say){
    WA.room.area.onEnter(k).subscribe(()=>WA.ui.banner.openBanner({id:k,text:say[k],bgColor:'#5a3222',textColor:'#fff4d6',closable:true,timeToClose:0}));
    WA.room.area.onLeave(k).subscribe(()=>WA.ui.banner.closeBanner());
  }
});
'''%(json.dumps(list(AREAS)),json.dumps(SAY,indent=1)))
open(out+'jojoba.js','a').write(open('./clock.js').read())
# reachability from start
from collections import deque
q=deque([(49,94)]);seen={(49,94)}
while q:
    x,y=q.popleft()
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        n=(x+a,y+b)
        if 0<=n[0]<W and 0<=n[1]<H and n not in seen and not coll[n[1],n[0]]: seen.add(n);q.append(n)
for k,(x,y,w,h,dx) in INFO.items(): print(k,'reach',sum((i,j) in seen for j in range(y,y+h) for i in range(x,x+w)),'of',int((~coll[y:y+h,x:x+w]).sum()))
print('gifts',[(int(x),int(y)) in seen or (int(x),int(y)-1) in seen for x,y in GP],'fires',fireT,'tiles',len(g.t),len(o.t),'reach total',len(seen),'openland',int((~coll).sum()))
def view(closed=True):
    v=ground.copy()
    def lay(d,f,im,c):
        for n,q in enumerate(d):
            if q: k=q-f;v.alpha_composite(im.crop((k%c*T,k//c*T,k%c*T+T,k//c*T+T)),(n%W*T,n//W*T))
    lay(B,fn,an,12);lay(A1,fa,ani,16);v.alpha_composite(above);lay(A2,fa,ani,16)
    if closed:
        for r in roofs.values(): v.alpha_composite(r)
    if closed:
        for d in RL.values(): lay(d,fa,ani,16)
    lay(A3,fa,ani,16);lay(SF,fa,ani,16);return v
v1=view(True);v1.convert('RGB').save(out+'../closed.png');v2=view(False);v2.convert('RGB').save(out+'../open.png')
for n,v in(('closed',v1),('open',v2)): v.convert('RGB').resize((W*16,H*16),Image.LANCZOS).save(out+f'../{n}-small.png')

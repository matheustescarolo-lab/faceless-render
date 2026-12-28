"""Ciudad de Panama procedural: costa, canal, calzada de Amador, relieve, edificios, barcos y Puente de las Americas. km->m"""
import numpy as np,cv2
rng=np.random.default_rng(7)
N=4096;X0,Y0,SZ=-11.,-9.,24.
def px(p): p=np.array(p,float); return np.stack([(p[:,0]-X0)/SZ*N,(p[:,1]-Y0)/SZ*N],1)
east=[(13.2,16),(13.2,9.3),(11,8.0),(9,7.1),(7.4,6.3),(6.9,5.7),(6.1,6.0),(5.2,5.6),(4.4,4.9),(3.8,4.1),(3.5,3.3),(3.25,2.75),(2.75,2.55),(2.45,2.0),(2.0,1.85),(1.75,2.25),(1.35,2.6),(.95,2.4),(.6,2.0),(.25,1.5),(0,1.05),(-.15,.5),(.12,.1),(.2,-.2),(-.05,-.38),(-.4,-.32),(-.8,-.5),(-1.3,-.6),(-1.8,-1.1),(-2.15,-1.65),(-2.5,-1.95),(-2.75,-1.75),(-3.0,-1.1),(-3.6,-.25),(-4.75,1.35),(-6.1,4.1),(-8.5,6.6),(-11.2,9.1),(-11.2,16)]
west=[(-11.2,8.3),(-8.9,6.1),(-6.6,3.75),(-5.25,1.1),(-4.15,-.5),(-3.75,-1.6),(-4.1,-2.6),(-4.9,-3.6),(-6.2,-4.5),(-7.2,-5.9),(-8.8,-7.0),(-11.2,-9.2)]
def noise(n,oct,seed,base=4,g=.5):
    r=np.random.default_rng(seed);o=np.zeros((n,n),'f4');a=1
    for k in range(oct):
        m=base*2**k
        if m>n:break
        o+=a*cv2.resize(r.standard_normal((m,m)).astype('f4'),(n,n),interpolation=cv2.INTER_CUBIC);a*=g
    return o/o.std()
L=np.zeros((N,N),np.uint8)
for p in(east,west): cv2.fillPoly(L,[px(p).astype(np.int32)],255)
nx=noise(N,8,3,32)*5;ny=noise(N,8,4,32)*5
gx,gy=np.meshgrid(np.arange(N,dtype='f4'),np.arange(N,dtype='f4'))
L=cv2.remap(L,gx+nx,gy+ny,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
cw=[(-2.45,-1.85),(-1.6,-2.6),(-.8,-3.25),(.1,-3.85),(.95,-4.25),(1.55,-4.8)]
road=np.zeros((N,N),np.uint8)
cv2.polylines(L,[px(cw).astype(np.int32)],False,255,13,cv2.LINE_AA)
for (x,y,r) in[(.1,-3.9,.23),(1.0,-4.3,.19),(1.6,-4.85,.25)]:
    c=px([(x,y)])[0];cv2.ellipse(L,(int(c[0]),int(c[1])),(int(r*N/SZ),int(r*.7*N/SZ)),40,0,360,255,-1)
cv2.polylines(road,[px(cw).astype(np.int32)],False,255,3,cv2.LINE_AA)
cc=[(.05,1.05),(.12,.55),(.42,.2),(.5,-.2),(.3,-.6),(-.1,-.75),(-.6,-.62),(-1.0,-.55)]   # Cinta Costera 3
from scipy.interpolate import splprep,splev
def spl(p,n=300):
    t,_=splprep(np.array(p).T,s=0);return np.stack(splev(np.linspace(0,1,n),t),1)
viad=np.zeros((N,N),np.uint8);cv2.polylines(viad,[px(spl(cc)).astype(np.int32)],False,255,4,cv2.LINE_AA)
co=[(3.4,2.9),(2.9,2.6),(1.35,2.68),(.95,2.5),(.55,2.08),(.2,1.55),(-.05,1.08)]
cv2.polylines(road,[px(spl(co[2:])).astype(np.int32)],False,255,6,cv2.LINE_AA)
m=(L>127).astype(np.uint8)
sd=(cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5))*SZ*1000/N
sd=cv2.GaussianBlur(sd,(0,0),1.2)
xs=X0+(np.arange(N)+.5)/N*SZ;ys=Y0+(np.arange(N)+.5)/N*SZ;XX,YY=np.meshgrid(xs,ys);XX=XX.astype('f4');YY=YY.astype('f4')
rid=1-np.abs(noise(N,9,11,5,.52))*.6; n2=noise(N,9,12,6)
inl=np.clip(sd/6000,0,1)
hill=np.clip((YY-.9*np.clip(XX,-3,9)*.8-4.6)/6,0,1)
H=np.clip(sd*.02,0,5)+inl*15*np.clip(1+n2*.5,0,3)+hill**1.2*330*np.clip(rid+.35,0,2)+hill*30*n2
H+=np.clip((-4.4-XX)/3,0,1)*np.clip(sd/900,0,1)*110*np.clip(rid+.3,0,2)
def bump(x,y,h,r,k=1.): 
    d=np.hypot(XX-x,(YY-y)*k)/r;return h*np.exp(-d*d*1.6)*(1+.12*rid)
H+=bump(-1.65,.85,190,.62,.8)+bump(-2.0,4.3,130,1.0)+bump(.1,-3.9,45,.2)+bump(1.0,-4.3,55,.17)+bump(1.6,-4.85,70,.2)+bump(-6.6,-1.2,240,1.1)
H=np.where(sd>0,H,0)*np.clip(sd/40,0,1)
# uso de suelo: R urbano  G torres  B via/viaducto  A selva
def blob(x,y,r):return np.exp(-(((XX-x)**2+(YY-y)**2)/r**2))
urb=np.clip((XX+3.2)/1.2,0,1)*np.clip(sd/30,0,1)*np.clip(1.25-H/95+.25*n2,0,1)*np.clip(1.15-hill*1.6+.3*noise(N,5,20,10),0,1)
urb=np.where(blob(-1.75,.85,.75)>.35,0,urb);urb*=1-blob(-2.0,4.3,1.1)
urb*=np.clip((YY+1.75+.25*n2)/.5,.0,1);urb=np.maximum(urb,blob(-2.45,-1.45,.45)*.35*np.clip(sd/60,0,1))
tow=np.clip(blob(2.2,2.4,.65)+blob(3.1,3.1,.65)+blob(1.0,2.75,.75)+blob(.3,2.2,.5)*.8+blob(1.9,3.5,.9)*.75+blob(7.1,6.5,.7)+blob(4.2,4.9,.7)*.5+blob(2.8,4.4,.7)*.35,0,1)*urb
jung=np.clip(1-urb*1.6,0,1)
LU=np.stack([urb,tow,road/255.*.6+0,jung],-1);LU=(np.clip(LU,0,1)*255).astype(np.uint8);LU[...,2]=np.maximum((road*.5).astype(np.uint8),viad)
G=np.stack([H,sd],-1).astype('f4')
def samp(A,x,y):
    i=np.clip(((x-X0)/SZ*N).astype(int),0,N-1);j=np.clip(((y-Y0)/SZ*N).astype(int),0,N-1);return A[j,i]
# edificios: x y z sx sy h rot tipo semilla
B=[]
def grid_b(xa,xb,ya,yb,st,ang,blk):
    n=int(max(xb-xa,yb-ya)*1.6*1000/st);i,j=np.meshgrid(np.arange(-n//2,n//2),np.arange(-n//2,n//2))
    k=((i%blk[0])!=0)&((j%blk[1])!=0);i=i[k];j=j[k];c,s=np.cos(ang),np.sin(ang)
    u=i*st;v=j*st;x=(xa+xb)/2+(u*c-v*s)/1000;y=(ya+yb)/2+(u*s+v*c)/1000
    q=(x>xa)&(x<xb)&(y>ya-1.)&(y<yb);return x[q],y[q]
x,y=grid_b(-3.4,9.5,-1.0,8.5,21,.62,(9,5))
u=samp(urb,x,y);t=samp(tow,x,y);sdv=samp(sd,x,y);r=rng.random(len(x))
k=(r<u*.93)&(sdv>38)&(samp(road,x,y)<20);x,y,t=x[k],y[k],t[k];n=len(x)
casco=np.hypot(x+.05,y-.02)<.42
h=np.where(rng.random(n)<.12,rng.uniform(9,22,n),rng.uniform(3.5,8,n))
h=np.where(casco,rng.uniform(9,15,n),h)*1.
typ=np.where(casco,2.,1.)
B.append(np.stack([x*1000,y*1000,samp(H,x,y)-1,rng.uniform(7.,10.2,n),rng.uniform(6.,10,n),h+1,0*x+.62+rng.choice([0,np.pi/2],n),typ,rng.random(n)],1))
x,y=grid_b(-1,8.8,.8,8,58,.62,(7,4));x+=rng.uniform(-.012,.012,len(x));y+=rng.uniform(-.012,.012,len(y))
t=samp(tow,x,y);k=(rng.random(len(x))<t*.85)&(samp(sd,x,y)>60);x,y,t=x[k],y[k],t[k];n=len(x)
h=(35+t*rng.gamma(3.2,42,n)).clip(30,275)
B.append(np.stack([x*1000,y*1000,samp(H,x,y)-1,rng.uniform(11,20,n),rng.uniform(10,17,n),h,.62+rng.uniform(-.5,.5,n),0*x+3,rng.random(n)],1))
# coronas de torres
T=B[-1];k=T[:,5]>90;C=T[k].copy();C[:,2]+=C[:,5];C[:,3]*=.55;C[:,4]*=.55;C[:,5]=rng.uniform(6,24,k.sum());B.append(C)
# F&F Tower: losas giradas
fx,fy=1450,3050
B.append(np.array([[fx,fy,5+i*7.8,15.5,15.5,7.0,.6+i*.105 if i>8 else .6,4,.5] for i in range(31)]))
B=np.concatenate(B).astype('f4')
# barcos: x y rumbo largo ancho tipo semilla v
S=[]
for q in range(34):
    a=rng.uniform(-1.9,.1);d=rng.uniform(2.2,9);S.append([1.5+d*np.cos(a),-3.2+d*np.sin(a)*.9,rng.normal(.9,.12),rng.uniform(180,330),0,rng.integers(0,3),rng.random(),0])
S+=[[-3.55,-1.95,2.2,335,0,0,.2,5],[-2.95,-3.0,-.95,290,0,0,.6,6],[-1.9,-4.0,2.2,250,0,1,.4,6],[-4.5,.42,2.15,300,0,0,.8,5],[-1.1,-1.55,.7,95,0,2,.3,9]]
for q in range(46): S.append([rng.uniform(-.9,2.6),rng.uniform(-2.9,1.4),rng.uniform(0,6.28),rng.uniform(12,34),0,3,rng.random(),rng.choice([0,0,8])])
S=np.array(S);S=S[samp(sd,S[:,0],S[:,1])<-70-S[:,3]*.12]
box=[] # partes: x y z sx sy h rot color(tipo 10+) semilla
wake=[]
cols=11
for s in S:
    x,y,r,l,_,ty,sd_,v=s;x*=1000;y*=1000;w=l*.145 if l>60 else l*.27;c,q=np.cos(r),np.sin(r)
    def add(a,b,z,sx,sy,h,t,sd2):box.append([x+a*c-b*q,y+a*q+b*c,z,sx,sy,h,r,t,sd2])
    hh=l*.045 if l>60 else 2.
    add(-l*.03,0,0,l*.44,w/2,hh,10,sd_);add(l*.43,0,0,l*.045,w*.34,hh*1.12,10,sd_);add(l*.475,0,0,l*.022,w*.17,hh*1.2,10,sd_)
    if ty==3: add(-l*.1,0,hh,l*.2,w*.33,2.5,12,.9);
    else:
        add(-l*.36,0,hh,l*.035,w*.46,l*.085,12,.5);add(-l*.42,0,hh,l*.018,w*.14,l*.1,12,.1)
        if ty==0:
            for a in np.arange(-.29,.40,.048):
                for b in np.linspace(-.41,.41,8):
                    if rng.random()<.96: add(l*a,w*b,hh,l*.0215,w*.052,2.6*rng.integers(3,8),11,rng.random())
        elif ty==1:
            add(l*.02,0,hh,l*.3,w*.04,3,12,.3)
            for a in(-.2,-.05,.1,.25): add(l*a,0,hh,l*.05,w*.36,1.5,13,sd_)
        else:
            for a in(-.22,-.08,.06,.2,.33): add(l*a,0,hh,l*.055,w*.35,2.2,13,.7)
    if v: wake.append([x,y,r,l,w,v])
# Puente de las Americas
A=np.array([-3050.,-1500.]);Bp=np.array([-4330.,-900.]);dv=Bp-A;LL=np.linalg.norm(dv);dv/=LL;rt=np.arctan2(dv[1],dv[0]);nv=np.array([-dv[1],dv[0]])
bz=61.;br=[]
def seg(p0,z0,p1,z1,w):
    pass
mid=(A+Bp)/2
br.append([*(mid-dv*175),bz-3,1075,5.5,3,rt,14,.5])
for i in range(-16,12):
    if abs(i)>2.6 or abs(i)==2: 
        p=mid+dv*i*78
        for sg in(-1,1): br.append([*(p+nv*sg*5),0,2.2,1.5,bz-3,rt,14,.4])
for i in np.linspace(-1,1,75):
    p=mid+dv*i*172;z=bz-14+82*(1-i*i)
    for sg in(-1,1):
        br.append([*(p+nv*sg*6),z,3.4,1.0,4.0,rt,15,.4])
        if int(round((i+1)*37))%4==0:
            lo,hi=min(z,bz),max(z,bz);br.append([*(p+nv*sg*6),lo,.5,.5,hi-lo,rt,15,.4])
    if int(round((i+1)*37))%4==0 and z>bz+8: br.append([*p,z+1,.8,6,1.2,rt,15,.4])
box=np.array(box+br,'f4')
np.savez('world.npz',G=G,LU=LU,B=B,O=box,W=np.array(wake,'f4'))
# malla no uniforme
def ax(a,b,n,far): 
    c=np.linspace(a,b,n);e=np.geomspace(.06,far,60);return np.r_[a-e[::-1],c,b+e]
gx=ax(X0+.1,X0+SZ-.1,620,75);gy=ax(Y0+.1,Y0+SZ-.1,620,75)
xx,yy=np.meshgrid(gx,gy);h=cv2.remap(G[...,0],((xx-X0)/SZ*N-.5).astype('f4'),((yy-Y0)/SZ*N-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# cordillera lejana
f=np.clip((yy-14)/25,0,1);h=h*np.clip(1-(np.maximum(xx-13,0)/8),.15,1)+f*(700+350*np.sin(xx*.21+1.3*np.sin(yy*.13))*np.cos(yy*.17+xx*.05)+140*np.sin(xx*1.1+yy*.4))*(np.maximum(h,0)>=0)
np.savez('mesh.npz',V=np.stack([xx*1000,yy*1000,h],-1).astype('f4'))
v=np.clip(LU[...,:3].astype('f4'),0,255);v[sd<0]=[120,60,20];v+=(H/3)[...,None];cv2.imwrite('map.jpg',cv2.resize(np.clip(v,0,255).astype(np.uint8)[::-1],(1100,1100)))
print(len(B),len(box),len(wake))

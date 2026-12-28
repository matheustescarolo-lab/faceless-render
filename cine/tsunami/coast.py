import numpy as np,cv2
rg=np.random.default_rng(11);_r=np.random.default_rng(2).random((256,256)).astype('f4')
def vn(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);i=np.floor(x).astype(int);j=np.floor(y).astype(int);u=x-i;v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);g=lambda a,b:_r[(j+b)&255,(i+a)&255]
    return (g(0,0)*(1-u)+g(1,0)*u)*(1-v)+(g(0,1)*(1-u)+g(1,1)*u)*v
def fbm(x,y,o=5):return sum(vn(x*2**k+k*7.3,y*2**k+k*3.1)*.5**(k+1) for k in range(o))
LH=(-150.,250.)      # faro
HL=(420.,-330.)      # mirador
def H(x,y):
    c=26*(fbm(y/420.,.5*np.ones_like(np.asarray(y,float)))-.5)*2;c=c+ -70*np.clip((np.abs(y)-700)/600,0,1)**2;X=x-c
    sea=-(np.maximum(-X,0)*.030+np.maximum(-X-260,0)*.012)+ (fbm(x/60.,y/60.)-.5)*2.2*np.clip(-X/60,0,1)
    land=np.minimum(X*.062,3.9)+np.clip((X-45)*.011,0,3.2);h=np.where(X>0,land,sea);h=np.maximum(h,-60)
    hill=np.clip((X-390)/900,0,1);h=h+hill**1.15*330*(fbm(x/520.,y/520.)*1.5+.05)+hill*26*(fbm(x/90.,y/90.)-.3)
    d=np.hypot(x-HL[0],(y-HL[1])*.8)/150.;h=h+62*np.exp(-(d**2.2)*1.4)*(1+.10*(fbm(x/30.,y/30.)-.5))
    # espigon del faro
    ax,ay=LH;bx,by=22.,175.;t=np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1);D=np.hypot(x-(ax+t*(bx-ax)),y-(ay+t*(by-ay)));top=2.3
    h=np.maximum(h,np.minimum(top,top-(D-np.where(t<.02,11,4.))*.75));return h
def world():
    N=4096;x0,y0=-1500.,-2048.;xs=x0+np.arange(N)+.5;ys=y0+np.arange(N)+.5;G=np.zeros((N,N),'f4')
    for k in range(0,N,256):X,Y=np.meshgrid(xs,ys[k:k+256]);G[k:k+256]=H(X,Y)
    gx=np.r_[np.linspace(-1500,-420,60),np.linspace(-410,700,560),np.geomspace(706,9000,150)];gy=np.linspace(-430,430,480);e=np.geomspace(436,9000,130);gy=np.r_[-e[::-1],gy,e]
    X,Y=np.meshgrid(gx,gy);Z=np.concatenate([H(X[k:k+100],Y[k:k+100]) for k in range(0,len(gy),100)]);i=np.arange(X.size).reshape(X.shape);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    return G,(x0,y0,4096.,0.),np.stack([X,Y,Z],-1).reshape(-1,3).astype('f4'),np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]).astype('i4')
def town():
    """instancias: x y z escala | rx ry rz semilla | tinte rgb mezcla"""
    I={k:[] for k in('house','house2','block','palm','palm2','tree','tree2','rock','rock2','car','lighthouse')}
    pal=[(.80,.74,.62),(.72,.40,.26),(.30,.52,.58),(.82,.80,.76),(.78,.60,.30),(.55,.62,.48),(.74,.52,.48)]
    def put(k,x,y,z,s=1,r=0,t=(1,1,1),m=0,rx=0,ry=0):I[k].append([x,y,z,s,rx,ry,r,rg.random(),*t,m])
    for bx in range(6):
        for by in range(-9,10):
            cx,cy=58+48*bx+24,by*72.
            for i,yy in enumerate(np.linspace(-25,25,4)):
                for s in(-1,1):
                    x,y=cx+s*10.5,cy+yy
                    if np.hypot(x-HL[0],y-HL[1])<150 or rg.random()<.07:
                        put('tree' if rg.random()<.5 else 'tree2',x,y,float(H(x,y)),rg.uniform(.7,1.1),rg.uniform(0,6));continue
                    t=np.array(pal[rg.integers(7)])*rg.uniform(.85,1.1);r=np.pi/2*(1 if s<0 else -1)+rg.normal(0,.02)
                    if bx in(1,2) and i in(1,) and rg.random()<.42:
                        put('block',cx,y+4,float(H(cx,y)),rg.uniform(.75,1.05),np.pi/2,t);continue
                    put('house2' if rg.random()<.4 else 'house',x,y,float(H(x,y))-.1,rg.uniform(.9,1.1),r,t)
            for _ in range(7):
                x=cx+rg.uniform(-20,20);y=cy+rg.uniform(-32,32);put('tree' if rg.random()<.5 else 'tree2',x,y,float(H(x,y))-.1,rg.uniform(.45,.85),rg.uniform(0,6))
            if rg.random()<.8:x=60.+rg.choice([-1.9,1.9])-2;y=cy+rg.uniform(-30,30);put('car',x,y,float(H(x,y))+.05,1.05,np.pi/2,[(.6,.05,.04),(.7,.7,.7),(.05,.12,.3),(.1,.1,.1),(.75,.6,.1)][rg.integers(5)],1)
    for y in np.arange(-700,700,11.):
        x=47+rg.uniform(-4,3);put('palm' if rg.random()<.5 else 'palm2',x,y+rg.uniform(-3,3),float(H(x,y))-.2,rg.uniform(.85,1.25),rg.uniform(0,6))
    n=5200;x=rg.uniform(360,1300,n);y=rg.uniform(-1300,1300,n);z=H(x,y);f=fbm(x/80,y/80);dl=np.hypot(x-HL[0],y-HL[1])
    for a,b,h,q,dd in zip(x,y,z,f,dl):
        if q>.44 and h>9 and dd>26:put('tree' if rg.random()<.5 else 'tree2',a,b,h-.3,rg.uniform(.8,1.5),rg.uniform(0,6))
    a=np.array(LH);b=np.array([22.,175.]);L=np.hypot(*(b-a));d=(b-a)/L;nn=np.array([-d[1],d[0]])
    for s in np.arange(-14,L-12,1.9):
        for g in(-1,1):
            for w in(0,1,2):
                o=(11 if s<8 else 4.6)+w*2.1+rg.uniform(-.5,.5);p=a+d*s+nn*g*o;put('rock' if rg.random()<.5 else 'rock2',p[0],p[1],2.2-w*1.35+rg.uniform(-.3,.3),rg.uniform(1.1,1.9),rg.uniform(0,6),rx=rg.uniform(0,6),ry=rg.uniform(0,6))
    for an in np.linspace(0,2*np.pi,46):
        for w in(0,1,2):
            o=11.5+w*2.2;put('rock' if rg.random()<.5 else 'rock2',a[0]+o*np.cos(an),a[1]+o*np.sin(an),2.1-w*1.5+rg.uniform(-.3,.3),rg.uniform(1.3,2.2),rg.uniform(0,6),rx=rg.uniform(0,6),ry=rg.uniform(0,6))
    put('lighthouse',*LH,2.6);return {k:np.array(v,'f4') for k,v in I.items() if v}

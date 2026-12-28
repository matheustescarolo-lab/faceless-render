"""Modelos propios por codigo (malla + color + material). Metros, X al frente, Z arriba."""
import numpy as np
from scipy.spatial.transform import Rotation as Ro
class MB:
    def __init__(s):s.v=[];s.f=[];s.n=0
    def add(s,P,N,F,c,m):
        P=np.asarray(P,float);N=np.asarray(N,float);c=np.broadcast_to(np.asarray(c,float),(len(P),3));s.v.append(np.c_[P,N,c,np.full(len(P),float(m))]);s.f.append(np.asarray(F)+s.n);s.n+=len(P);return s
    def get(s):return np.concatenate(s.v).astype('f4'),np.concatenate(s.f).astype('i4')
def tf(P,N,pos=(0,0,0),rot=(0,0,0),sc=1):
    R=Ro.from_euler('xyz',rot).as_matrix();sc=np.broadcast_to(sc,(3,));N=N/sc@R.T;return P*sc@R.T+np.array(pos),N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def grid(P,closed=True,cap=False):
    """P: (a,b,3) superficie parametrica con normales suaves"""
    a,b=P.shape[:2];du=np.gradient(P,axis=0);
    dv=(np.roll(P,-1,1)-np.roll(P,1,1)) if closed else np.gradient(P,axis=1)
    N=np.cross(du,dv);l=np.linalg.norm(N,axis=2,keepdims=True)
    for k in(0,-1):
        if (l[k]<1e-7).any():N[k]=N[1 if k==0 else -2]
    N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9)
    i=np.arange(a*b).reshape(a,b);j=np.roll(i,-1,1);q=np.stack([i[:-1],i[1:],j[1:],j[:-1]],-1);q=(q if closed else q[:,:-1]).reshape(-1,4)
    return P.reshape(-1,3),N.reshape(-1,3),np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
def out(P,N,c=None):
    c=P.mean(0) if c is None else c;return N if ((P-c)*N).sum()>0 else -N
def lathe(prof,seg=24,ax='z'):
    p=np.array(prof,float);t=np.linspace(0,2*np.pi,seg,endpoint=False);x=p[:,1:2]*np.cos(t);y=p[:,1:2]*np.sin(t);z=np.repeat(p[:,:1],seg,1)
    P=np.stack([x,y,z] if ax=='z' else [z,x,y],-1);P,N,F=grid(P);return P,out(P,N),F
def box(sx,sy,sz,z0=False):
    P=[];N=[];F=[]
    for a in range(3):
        for s in(-1,1):
            n=np.zeros(3);n[a]=s;u=np.roll(n,1);v=np.cross(n,u);k=len(P)
            for x,y in((-1,-1),(1,-1),(1,1),(-1,1)):P.append(n+u*x+v*y);N.append(n)
            F+=[[k,k+1,k+2],[k,k+2,k+3]]
    P=np.array(P)*[sx/2,sy/2,sz/2];
    if z0:P[:,2]+=sz/2
    return P,np.array(N,float),np.array(F)
def sph(r=1,n=14,sc=(1,1,1)):
    P,N,F=lathe([(-np.cos(a)*r,np.sin(a)*r+1e-6) for a in np.linspace(0,np.pi,n)],n*2);P,N=tf(P,N,sc=np.array(sc,float));return P,N,F
def tube(path,r,seg=8):
    p=np.array(path,float);d=np.gradient(p,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);up=np.array([0,0,1.]) if abs(d[0,2])<.9 else np.array([1.,0,0]);a=np.cross(d,up);a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.cross(d,a);t=np.linspace(0,2*np.pi,seg,endpoint=False)
    r=np.broadcast_to(r,(len(p),));P=p[:,None]+(a[:,None]*np.cos(t)[None,:,None]+b[:,None]*np.sin(t)[None,:,None])*r[:,None,None];P,N,F=grid(P);c=np.repeat(p,seg,0);N*=np.sign(((P-c)*N).sum(1,keepdims=True)+1e-9);return P,N,F
def foil(n=22,th=.12):
    x=.5*(1-np.cos(np.linspace(0,np.pi,n)));y=5*th*(.2969*np.sqrt(x)-.126*x-.3516*x**2+.2843*x**3-.1036*x**4);return np.r_[np.c_[x,y][::-1],np.c_[x,-y][1:-1]]
def wing(sec,th=.12):
    """sec: lista de (x borde ataque, y, z, cuerda, grosor)"""
    P=[]
    for x,y,z,c,k in sec:f=foil(th=th*k);P.append(np.c_[x-f[:,0]*c,np.full(len(f),y),z+f[:,1]*c])
    P=np.array(P);Q,N,F=grid(P);return Q,out(Q,N),F
W=(.86,.87,.88);TE=(.02,.30,.36);DK=(.05,.055,.06);GR=(.45,.46,.47)
def airliner():
    m=MB();s=np.r_[np.linspace(0,1,14)**2*4.6,np.linspace(5.2,27,30),np.linspace(27.6,38,22)];r=np.where(s<4.6,2.0*np.sqrt(np.clip(1-(1-s/4.6)**2.1,0,1)),2.0)
    k=np.clip((s-26)/12,0,1);r=r*(1-k**1.55*.86);zc=np.where(s<4.6,-.42*(1-s/4.6)**1.6,0)+k**1.7*1.35;t=np.linspace(0,2*np.pi,48,endpoint=False)
    P=np.stack([np.repeat((17-s)[:,None],48,1),r[:,None]*np.cos(t),zc[:,None]+r[:,None]*np.sin(t)*1.04],-1);Q,N,F=grid(P);m.add(Q,out(Q,N),F,W,2)
    for g in(-1,1):
        m.add(*wing([(4.4,g*1.2,-1.0,7.6,1.15),(1.2,g*6,-.62,4.6,1),(-4.6,g*15.6,.35,1.9,.8),(-5.3,g*16.6,.6,1.45,.7),(-6.3,g*17.0,1.5,.95,.7),(-7.1,g*17.2,2.6,.45,.7)]),(.62,.64,.66),1)
        m.add(*wing([(-15.6,g*.4,1.3,3.7,.9),(-18.9,g*6.4,1.9,1.35,.8)],.1),(.7,.71,.73),1)
        pr=[(2.6,.02),(2.6,.95),(2.75,1.12),(2.2,1.27),(.8,1.30),(-.8,1.12),(-1.5,.92),(-1.5,.7),(-2.5,.42),(-3.1,.05)]
        Q,N,F=lathe([(b[0],b[1]) for b in pr[1:]],32,'x');m.add(Q+[1.9,g*5.6,-2.05],N,F,TE,1)
        Q,N,F=lathe([(2.65,1.0),(2.0,.98),(1.7,.96)],32,'x');m.add(Q+[1.9,g*5.6,-2.05],-N,F,(.6,.6,.62),1)
        Q,N,F=lathe([(1.75,.96),(1.78,.3),(2.25,.02)],32,'x');m.add(Q+[1.9,g*5.6,-2.05],np.tile([1.,0,0],(len(Q),1)),F,(.09,.09,.1),7)
        Q,N,F=box(3.4,.28,1.0);m.add(Q+[.6,g*5.6,-1.0],N,F,W,1)
    Q,N,F=wing([(-13.2,1.6,0,6.0,.8),(-14.9,3.0,0,4.6,.8),(-18.6,8.3,0,2.0,.8)],.1);R=np.array([[1,0,0],[0,0,1],[0,1,0.]]);m.add(Q@R,N@R,F,TE,1)
    return m.get()
def hullP(L,B,D,n=46,fl=.35):
    """casco por secciones: x de popa a proa"""
    x=np.linspace(-L/2,L/2,n);u=(x+L/2)/L;zz=np.linspace(0,1,16);P=[]
    for ui,xi in zip(u,x):
        bow=np.clip((ui-.80)/.20,0,1);st=np.clip((.12-ui)/.12,0,1);row=[]
        for side in(1,-1):
            q=[]
            for z in (zz if side==1 else zz[::-1]):
                wl=(1-bow**2.0)*(1-st**2*.45*(1-z));wd=(1-bow**3.2)*(1-st**2*.12);b=(wl*(1-z**1.6)+wd*z**1.6)*np.clip(z/.12,0,1)**.35
                q.append((xi+bow*z*L*.028,side*max(b,.004)*B/2,z*D*(1+.16*bow**2)))
            row+=q
        P.append(row)
    return np.array(P)
def ship():
    rg=np.random.default_rng(4);m=MB();L,B,D=220,31,19;P=hullP(L,B,D);Q,N,F=grid(P,closed=False);N=np.where((Q[:,1:2]*N[:,1:2])<0,-N,N);m.add(Q,N,F,(.03,.09,.17),3)
    e=P[:,15];w=P[:,16];A=np.stack([e,w],1);Q,N,F=grid(A,closed=False);m.add(Q-[0,0,.8],np.tile([0,0,1.],(len(Q),1)),F,(.26,.10,.07),0)
    q=P[0];Q=np.r_[q,[[-L/2,0,D/2]]];n=len(q);m.add(Q,np.tile([-1.,0,0],(n+1,1)),[[i,i+1,n] for i in range(n-1)],(.03,.09,.17),0)
    cols=np.array([(.46,.06,.04),(.04,.13,.34),(.06,.26,.17),(.58,.24,.04),(.5,.5,.48),(.30,.05,.05),(.04,.24,.38),(.62,.48,.10),(.16,.17,.18)])
    for i,xx in enumerate(np.arange(-58,92,12.9)):
        h=rg.integers(4,7) if xx<70 else 3
        for j in range(12):
            jj=(j-5.5)*2.52
            if abs(jj)>B/2*(1-np.clip((xx+110)/220-.80,0,1)*2.6)-1.2:continue
            for k in range(h-(rg.random()<.25)):Q,N,F=box(12.2,2.44,2.55,True);m.add(Q+[xx,jj,D-.8+k*2.6],N,F,cols[rg.integers(9)]*rg.uniform(.75,1.15),4)
    for (x,sx,sy,z,h) in[(-76,13,29,D-.8,20),(-76,12,33,D+19,3.2),(-76,9,24,D+22.2,2.4),(-92,8,9,D-.8,20)]:Q,N,F=box(sx,sy,h,True);m.add(Q+[x,0,z],N,F,(.80,.80,.78) if x>-90 else TE,6 if h>3 and x>-90 else 0)
    m.add(*[a+[-76,0,D+24.6] if i==0 else a for i,a in enumerate(lathe([(0,.5),(9,.25)],8))],W,0)
    m.add(*tf2(lathe([(0,.45),(14,.25)],8),(98,0,D+1.5)),W,0)
    for g in(-1,1):
        for x in np.arange(-100,104,3.):Q,N,F=box(.08,.08,1.1,True);y=B/2*(1-np.clip((x/220+.5-.80)/.2,0,1)**3.2)-.3;m.add(Q+[x+np.clip((x/220+.5-.8)/.2,0,1)*6,g*y,D-.8],N,F,(.8,.8,.8),0)
    return m.get()
def tf2(g,pos,rot=(0,0,0),sc=1):P,N,F=g;P,N=tf(P,N,pos,rot,sc);return P,N,F
def lighthouse():
    m=MB();R=lambda z:4.2-1.75*(z/24)**.8
    for i in range(6):
        z=np.linspace(i*4,i*4+4,6);m.add(*lathe([(a,R(a)) for a in z],40),(.84,.83,.80) if i%2==0 else (.55,.045,.035),0)
    m.add(*lathe([(-3,6.6),(-.2,6.4),(0,6.0),(.6,4.6),(.6,4.2)],40),(.42,.41,.38),0)
    m.add(*lathe([(23.4,R(24)),(24.2,3.5),(24.6,3.5),(24.6,1.5)],40),(.10,.10,.11),0);m.add(*lathe([(24.6,1.55),(25.3,1.55),(25.3,1.5)],32),(.55,.045,.035),0)
    m.add(*lathe([(25.3,1.48),(28.2,1.48)],32),(.6,.62,.6),8);m.add(*lathe([(28.2,1.75),(28.6,1.7),(30,.25),(30.4,.22),(30.9,.02)],32),(.55,.045,.035),0)
    for a in np.linspace(0,2*np.pi,28,endpoint=False):
        m.add(*tf2(box(.07,.07,1.15,True),(3.35*np.cos(a),3.35*np.sin(a),24.6)),DK,0)
        if abs(np.sin(a*4))<.01:m.add(*tf2(box(.09,.09,2.9,True),(1.5*np.cos(a),1.5*np.sin(a),25.3)),DK,0)
    for z in(25.2,25.75):m.add(*lathe([(z,3.32),(z+.03,3.38),(z+.06,3.32)],40),DK,0)
    for i,z in enumerate((6,11,16,20.5)):a=-1.9+i*.5;m.add(*tf2(box(.35,1.0,1.7),(R(z)*np.cos(a),R(z)*np.sin(a),z),(0,0,a)),DK,0)
    m.add(*tf2(box(.5,1.6,2.8,True),(4.1*np.cos(-2.2),4.1*np.sin(-2.2),.6),(0,0,-2.2)),(.10,.16,.20),0)
    return m.get()
def house(two=False):
    m=MB();h=6.2 if two else 3.4;w,d=9,7.5;m.add(*box(w,d,h,True),(1,1,1),5);r=2.3;o=.55
    P=[];F=[];N=[]
    for g in(-1,1):
        n=np.array([0,g*r,d/2+o]);n/=np.linalg.norm(n);k=len(P);P+=[(-w/2-o,g*(d/2+o),h-.25),(w/2+o,g*(d/2+o),h-.25),(w/2+o,0,h+r),(-w/2-o,0,h+r)];N+=[n]*4;F+=[[k,k+1,k+2],[k,k+2,k+3]]
    m.add(P,N,F,(.40,.12,.065),9)
    for g in(-1,1):m.add([(g*w/2,-d/2,h),(g*w/2,d/2,h),(g*w/2,0,h+r)],[[g,0,0]]*3,[[0,1,2]],(.9,.9,.9),0)
    m.add(*tf2(box(.9,.9,2.2),(2,1.6,h+1.6)),(.45,.3,.25),0);m.add(*tf2(box(3.2,1.6,.15),(0,-d/2-.8,2.7)),(.35,.2,.12),0)
    return m.get()
def block():
    m=MB();m.add(*box(20,13,24,True),(1,1,1),6)
    for i in range(1,8):m.add(*tf2(box(18,1.3,.18),(0,-7.1,i*3-.1)),(.8,.8,.78),0);m.add(*tf2(box(18,.06,.95),(0,-7.7,i*3+.45)),(.30,.38,.42),0)
    m.add(*tf2(box(21,14,.8),(0,0,24.2)),(.7,.7,.68),0);m.add(*tf2(box(5,4,3),(3,1,26)),(.6,.6,.58),0);return m.get()
def palm(seed=0):
    rg=np.random.default_rng(seed);m=MB();H=9.5;s=np.linspace(0,1,12);b=np.c_[1.7*s**2,.3*np.sin(s*2),H*s];m.add(*tube(b,.24-.1*s,8),(.30,.24,.17),0);c=b[-1]
    for i in range(15):
        a=i*2.4+rg.uniform(-.2,.2);el=rg.uniform(.1,1.0);L=rg.uniform(3.4,4.6);u=np.linspace(0,1,12);r=L*u*np.cos(el*.6);z=L*(np.sin(el)*u-1.15*u**2);sp=np.c_[r*np.cos(a),r*np.sin(a),z]+c;sd=np.array([-np.sin(a),np.cos(a),0]);w=1.0*np.sin(np.pi*np.clip(u*.92+.08,0,1))**.7
        for g in(-1,1):
            P=[];F=[]
            for j in range(11):
                for q in(0,.5):
                    p=sp[j]*(1-q)+sp[j+1]*q;t=(sp[j+1]-sp[j]);k=len(P);e=p+sd*g*w[j]+t*.9-[0,0,.45*w[j]];P+=[p,p+t*.42,e];F.append([k,k+1,k+2])
            P=np.array(P);n=np.cross(P[1::3]-P[0::3],P[2::3]-P[0::3]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;n*=np.sign(n[:,2:]+1e-9);m.add(P,np.repeat(n,3,0),F,(.075,.15,.035),10)
    for i in range(5):m.add(*tf2(sph(.17,7),c+[.3*np.cos(i*1.3),.3*np.sin(i*1.3),-.25]),(.2,.14,.05),0)
    return m.get()
def tree(seed=0):
    rg=np.random.default_rng(seed);m=MB();m.add(*tube([(0,0,0),(.1,0,2),(0,.1,4)],[.3,.22,.15],6),(.2,.15,.1),0)
    for i in range(6):
        P,N,F=sph(1,10);k=1+.16*np.sin(P[:,0]*5+i)*np.cos(P[:,1]*6+i*2)+.10*np.sin(P[:,2]*9+i);P=P*k[:,None]*rg.uniform(1.6,2.5)*[1,1,.8];m.add(P+[*rg.uniform(-1.8,1.8,2),rg.uniform(4,6.6)],N,F,np.array((.045,.085,.024))*rg.uniform(.8,1.25),10)
    return m.get()
def boat():
    m=MB();P=hullP(7.5,2.5,1.25,24);Q,N,F=grid(P,closed=False);N=np.where((Q[:,1:2]*N[:,1:2])<0,-N,N);m.add(Q,N,F,(1,1,1),0);A=np.stack([P[:,15],P[:,16]],1);Q,N,F=grid(A,closed=False);m.add(Q-[0,0,.25],np.tile([0,0,1.],(len(Q),1)),F,(.42,.30,.18),0)
    q=P[0];m.add(np.r_[q,[[-3.75,0,.6]]],np.tile([-1.,0,0],(len(q)+1,1)),[[i,i+1,len(q)] for i in range(len(q)-1)],(1,1,1),0)
    m.add(*tf2(box(1.9,1.5,1.5,True),(-.3,0,.95)),(.85,.85,.83),0);m.add(*tf2(box(2.3,1.8,.1),(-.3,0,2.5)),(.05,.25,.35),0);m.add(*tf2(box(.1,1.3,.6),(.67,0,1.95)),DK,7);m.add(*tf2(box(.5,.4,1.0),(-3.9,0,.9)),DK,0);return m.get()
def person(k=0):
    rg=np.random.default_rng(k);m=MB();sk=[(.42,.26,.17),(.55,.36,.25),(.24,.14,.09)][k%3];sh=[(.62,.10,.06),(.08,.22,.42),(.75,.62,.2)][k%3];pn=[(.05,.07,.13),(.12,.10,.08),(.07,.08,.09)][k%3]
    for g in(-1,1):
        m.add(*tube([(0,g*.09,.93),(.02,g*.105,.5),(-.02,g*.11,.08)],[.095,.068,.05],10),pn,0);m.add(*tf2(sph(.1,8,(1.35,.55,.5)),(.05,g*.11,.05)),DK,0)
        el=(.05,g*.255,1.13) if not(k==0 and g==1) else (.18,g*.34,1.48);ha=(.12,g*.25,.88) if not(k==0 and g==1) else (.62,g*.30,1.58)
        m.add(*tf2(sph(.066,9),(0,g*.172,1.405)),sh,0);m.add(*tube([(0,g*.175,1.42),el],[.060,.046],8),sh,0);m.add(*tube([el,ha],[.043,.033],8),sk,0);m.add(*tf2(sph(.048,7),ha),sk,0)
    m.add(*tf2(lathe([(.88,.02),(.9,.15),(1.05,.145),(1.25,.17),(1.40,.19),(1.47,.12),(1.5,.055)],16),(0,0,0),sc=(.72,1.08,1)),sh,0)
    m.add(*tube([(0,0,1.46),(.01,0,1.58)],[.052,.05],8),sk,0);m.add(*tf2(sph(.108,12,(1,.86,1.18)),(.015,0,1.67)),sk,0);m.add(*tf2(sph(.116,12,(1,.9,1.1)),(-.018,0,1.70)),(.03,.02,.015),0)
    if k==1:m.add(*tf2(sph(.09,9,(.8,1,2.2)),(-.1,0,1.55)),(.03,.02,.015),0)
    return m.get()
def grass():
    rg=np.random.default_rng(8);P=[];N=[];F=[]
    for i in range(26):
        a=rg.uniform(0,6.28);r=rg.uniform(0,.22);h=rg.uniform(.10,.30);b=np.array([r*np.cos(a),r*np.sin(a),0]);d=np.array([np.cos(a*3),np.sin(a*3),0]);s=np.array([-d[1],d[0],0])*.008;k=len(P);P+=[b-s,b+s,b+d*h*.25+[0,0,h*.65]+s*.7,b+d*h*.25+[0,0,h*.65]-s*.7,b+d*h*.6+[0,0,h]];n=-d*.5+np.array([0,0,.9]);N+=[n/np.linalg.norm(n)]*5;F+=[[k,k+1,k+2],[k,k+2,k+3],[k+3,k+2,k+4]]
    return MB().add(P,N,F,(.12,.20,.045),10).get()
def missile():
    m=MB();r=.09;p=[(1.55-.16*(1-np.cos(a)),r*np.sin(a)) for a in np.linspace(0,np.pi/2,9)]
    m.add(*lathe([(1.55-.13*(1-np.cos(a))**1.,.075*np.sin(a)+1e-4) for a in np.linspace(0,np.pi/2,9)],28,'x'),(.03,.035,.05),7)
    m.add(*lathe([(1.42,.0755),(1.41,.088),(1.05,.0905),(1.04,.0905)],28,'x'),(.30,.31,.32),1);m.add(*lathe([(1.04,.0915),(.62,.0915)],28,'x'),(.62,.64,.65),1);m.add(*lathe([(.62,.093),(.58,.093)],28,'x'),(.50,.36,.05),1)
    m.add(*lathe([(.58,.0915),(-1.32,.0915)],28,'x'),(.66,.68,.69),1);m.add(*lathe([(-.2,.0935),(-.26,.0935)],28,'x'),(.28,.13,.05),1);m.add(*lathe([(-1.32,.0935),(-1.50,.0935),(-1.52,.08)],28,'x'),(.13,.13,.13),1);m.add(*lathe([(-1.50,.078),(-1.44,.045),(-1.40,.001)],28,'x'),(1.,.55,.2),12)
    for x in(.2,-.75):m.add(*lathe([(x,.0925),(x-.012,.0925)],28,'x'),(.2,.2,.2),0)
    for k in range(4):
        a=np.pi/4+k*np.pi/2;R=np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]])
        for sec in([(1.0,.085,0,.26,1),(.80,.34,0,.07,1)],[(-.92,.085,0,.56,1),(-1.12,.36,0,.33,1)]):P,N,F=wing(sec,.035);m.add(P@R,N@R,F,(.42,.44,.45),1)
    return m.get()
def pilot():
    m=MB();G=(.055,.072,.045)
    m.add(*tf2(box(.16,.46,.95),(-.36,0,-.22),(0,-.22,0)),(.018,.018,.018),0);m.add(*tf2(box(.16,.36,.30),(-.27,0,.12),(0,-.12,0)),(.03,.03,.025),0)
    for g in(-1,1):m.add(*tube([(-.42,g*.21,-.7),(-.30,g*.21,.28)],[.022,.022],8),(.05,.05,.05),0);m.add(*tube([(-.08,g*.19,-.30),(.14,g*.26,-.52),(.36,g*.17,-.62)],[.07,.06,.05],10),G,0);m.add(*tf2(sph(.085,9),(-.07,g*.18,-.285)),G,0);m.add(*tube([(-.10,g*.085,-.19),(.045,g*.095,-.32),(.075,g*.09,-.58)],[.018,.024,.024],7),(.045,.05,.035),0)
    m.add(*tf2(sph(.2,14,(.72,1.05,1.5)),(-.10,0,-.50)),G,0);m.add(*tf2(box(.09,.26,.22),(.03,0,-.52)),(.035,.042,.028),0)
    m.add(*tube([(-.09,0,-.28),(-.04,0,-.10)],[.07,.066],12),(.10,.09,.07),0)
    P,N,F=sph(.152,26,(1.06,.90,1.0));P[:,2]=np.maximum(P[:,2],-.118);m.add(P+[-.03,0,.03],N,F,(.20,.215,.23),1)
    P,N,F=sph(.160,30,(1.03,.93,.98));q=(P[:,0]>.035)&(P[:,2]>-.055)&(P[:,2]<.098);F=F[q[F].all(1)];m.add(P+[-.028,0,.03],N,F,(.02,.02,.02),13)
    m.add(*tf2(sph(.066,14,(1.15,.92,1.0)),(.088,0,-.072)),(.055,.06,.058),0);m.add(*tf2(lathe([(-.03,.036),(.035,.036),(.045,.028),(.045,.001)],16,'x'),(.145,0,-.088),(0,.45,0)),(.03,.03,.03),0)
    m.add(*tube([(.16,0,-.115),(.15,.02,-.22),(.08,.10,-.33),(.03,.19,-.42)],[.021]*4,10),(.07,.075,.07),4)
    m.add(*tf2(box(.16,.60,.30),(.62,0,-.62),(0,.5,0)),(.03,.03,.03),0);m.add(*tf2(box(.02,.16,.13),(.60,0,-.38),(0,-.5,0)),(.02,.03,.03),7)
    return m.get()
def rock(seed=0):
    P,N,F=sph(1,12);rg=np.random.default_rng(seed);d=rg.normal(size=(9,3));d/=np.linalg.norm(d,axis=1,keepdims=True);o=rg.uniform(.62,.85,9)
    for a,b in zip(d,o):h=P@a;P=P-np.maximum(h-b,0)[:,None]*a
    n=np.zeros_like(P);fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);Q=P[F].reshape(-1,3);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9;fn*=np.sign((fn*Q[::3]).sum(1,keepdims=True)+1e-9);m=MB();m.add(Q,np.repeat(fn,3,0),np.arange(len(Q)).reshape(-1,3),(.21,.20,.18),11);return m.get()
def car():
    m=MB();y=np.array([-.9,-.82,.82,.9]);pr=[(2.1,.35),(2.15,.7),(1.1,.95),(.5,1.42),(-1.0,1.45),(-1.8,1.0),(-2.1,.95),(-2.1,.35)];n=len(pr);P=np.array([[(a,yy*(1 if b<1 else .84),b) for a,b in pr] for yy in(-.88,.88)]);Q,N,F=grid(P.transpose(1,0,2),closed=False);m.add(Q,out(Q,N),F,(1,1,1),1)
    for g in(0,1):p=P[g];m.add(np.r_[p,[[0,p[0,1],.8]]],np.tile([0,1. if g else -1.,0],(n+1,1)),[[i,(i+1)%n,n] for i in range(n)],(1,1,1),1);m.add(*tf2(box(1.9,.04,.42),(-.3,(1 if g else -1)*.82,1.17)),DK,7)
    for x in(-1.3,1.35):
        for g in(-1,1):m.add(*tf2(lathe([(-.12,.02),(-.12,.33),(.12,.33),(.12,.02)],16),(x,g*.8,.33),(np.pi/2,0,0)),DK,0)
    return m.get()
ALL=dict(airliner=airliner,ship=ship,lighthouse=lighthouse,house=house,house2=lambda:house(True),block=block,palm=palm,palm2=lambda:palm(5),tree=tree,tree2=lambda:tree(3),boat=boat,p0=lambda:person(0),p1=lambda:person(1),p2=lambda:person(2),rock=rock,missile=missile,pilot=pilot,grass=grass,rock2=lambda:rock(6),car=car)
if __name__=='__main__':
    for k,f in ALL.items():
        v,i=f();print(k,len(v),len(i),v[:,:3].min(0).round(1),v[:,:3].max(0).round(1),np.isnan(v).sum());assert i.max()<len(v)

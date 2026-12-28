"""F-15 procedural: fuselaje por SDF (secciones superelipticas + union suave) + alas/colas/misiles lofteados. Todo en numpy."""
import numpy as np
from skimage.measure import marching_cubes
S0=9.72
def ip(s,tab):
    t=np.array(tab,float); from scipy.interpolate import PchipInterpolator as P
    return [P(t[:,0],t[:,i],extrapolate=False)(s) for i in range(1,t.shape[1])]
def smin(a,b,k): 
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def sec(y,z,cy,hw,top,bot,n):
    zc=(top+bot)/2; hh=np.maximum((top-bot)/2,1e-3); hw=np.maximum(hw,1e-3)
    q=(np.abs((y-cy)/hw)**n+np.abs((z-zc)/hh)**n)**(1/n)
    return (q-1)*np.minimum(hw,hh)
def body():
    h=.03
    s=np.arange(-.09,18.2,h); y=np.arange(-.03*2,2.25,h); z=np.arange(-1.2,1.55,h)
    Y,Z=np.meshgrid(y,z,indexing='ij'); Y=Y[None];Z=Z[None]
    F=[]
    for c in np.array_split(s,40):
        q=c[:,None,None]
        g=lambda tab:[np.nan_to_num(v,nan=0.)[:,None,None] for v in ip(c,tab)]
        def cap(a,b): return np.maximum(a-q,q-b)
        hw,t,b,n=g([[0,.01,-.21,-.23,2],[.25,.10,-.12,-.33,2],[.6,.195,-.03,-.43,2],[1.2,.34,.11,-.56,2],[2,.49,.26,-.67,2.1],[3,.61,.42,-.75,2.2],[4,.70,.55,-.79,2.4],[5,.75,.62,-.81,2.5],[6,.79,.66,-.81,2.6],[7.5,.86,.70,-.78,2.8],[9,.95,.70,-.72,3],[11,.95,.64,-.66,3],[13,.80,.54,-.55,2.6],[15,.52,.42,-.42,2.2],[16.6,.25,.22,-.2,2],[17.4,.03,.06,.0,2]])
        d=np.maximum(sec(Y,Z,0,hw,t,b,np.maximum(n,2)),cap(0,17.4))
        hw,t,b=g([[2.95,.10,.42,.1],[3.4,.31,.72,.1],[3.9,.42,1.02,.1],[4.6,.49,1.26,.1],[5.3,.51,1.33,.1],[6.1,.50,1.25,.1],[7,.46,1.09,.1],[8.2,.42,.95,.1],[10,.38,.80,.1],[12.5,.26,.60,.1],[14,.1,.45,.1]])
        d=smin(d,np.maximum(sec(Y,Z,0,hw,t,b,2.2),cap(2.95,14)),.06)
        # toma/gondola
        cy,hw,t,b,n=g([[5.3,1.29,.47,.46,-.94,9],[7,1.29,.50,.46,-.97,8],[9,1.24,.60,.45,-.97,6],[11,1.12,.70,.44,-.90,4.5],[13,.97,.74,.44,-.82,3.4],[15,.83,.68,.44,-.74,2.5],[16.5,.74,.61,.44,-.74,2.05],[17.5,.72,.55,.40,-.69,2]])
        nac=np.maximum(sec(Y,Z,cy,hw,t,b,np.maximum(n,2)),cap(5.3,17.5))
        lip=(5.55+(.46-Z)*1.05)-q; nac=np.maximum(nac,lip*.7)
        inn=np.maximum(sec(Y,Z,cy,hw-.055,t-.055,b+.055,np.maximum(n,2)),cap(5,10.0))
        # carenado hombro y botalones
        hw,t,b=g([[7.2,1.3,.40,.2],[8.2,1.85,.43,.12],[10,1.98,.44,.08],[13,2.0,.42,.02],[15,1.98,.36,.0],[16.5,1.95,.30,.02],[17.9,1.9,.22,.08]])
        sh=np.maximum(sec(Y,Z,0,hw,t,b,8),cap(7.2,15.2))
        cy2,hw2,t2,b2=g([[12.4,1.72,.1,.32,.1],[13.4,1.72,.27,.40,-.12],[16,1.72,.27,.36,-.2],[17.4,1.72,.20,.27,-.12],[18.05,1.72,.03,.1,.04]])
        bo=np.maximum(sec(Y,Z,cy2,hw2,t2,b2,3),cap(12.4,18.05))
        d=smin(d,np.maximum(sh,-1e3),.10)
        nac=np.maximum(nac,-inn)
        d=np.where(q>7.4,smin(d,nac,.13),np.minimum(d,nac)); d=np.maximum(d,-np.where(q<10,inn,1e3))
        d=smin(d,bo,.10)
        F.append(np.broadcast_to(d,(len(c),len(y),len(z))).astype(np.float32))
    F=np.concatenate(F)
    # espejo
    F=np.concatenate([F[:,:2:-1,:],F[:,2:,:]],1); y2=np.concatenate([-y[:2:-1],y[2:]])
    v,f,nn,_=marching_cubes(F,0,spacing=(h,h,h))
    v+= [s[0],y2[0],z[0]]
    P=np.stack([S0-v[:,0],v[:,1],v[:,2]],1); N=np.stack([-nn[:,0],nn[:,1],nn[:,2]],1)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    if (N[P[:,2]>1.2][:,2].mean()<0): N=-N
    inside=((v[:,0]<9.98)&(np.abs(np.abs(v[:,1])-1.27)<.5)&(v[:,2]<.42)&(v[:,2]>-.93))
    # interior de la toma: normal apunta hacia el eje del conducto
    m=np.zeros(len(P)); cyv=np.sign(v[:,1])*1.27
    inw=(N[:,1]*(cyv-v[:,1])+N[:,2]*(-.25-v[:,2]))>0
    m[inside&inw&(v[:,0]>5.75+(.46-v[:,2])*1.05)]=5
    return P,N,f[:,::-1],m
def smooth(P,F):
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P)
    for i in range(3): np.add.at(N,F[:,i],fn)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def grid(G,mat,flip=False,center=None):
    a,b,_=G.shape; P=G.reshape(-1,3); i=np.arange(a*b).reshape(a,b)
    q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    F=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); 
    if flip:F=F[:,::-1]
    return P,smooth(P,F),F,np.full(len(P),float(mat))
def surf(le,te,ys,z0,dz,tc,mat=0,vert=None,nc=30):
    """ala/estabilizador: dos caras con perfil biconvexo. le/te: s en funcion de y"""
    out=[]; u=(1-np.cos(np.linspace(0,np.pi,nc)))/2
    prof=1.0*(2.9*np.sqrt(u+1e-4)*(1-u)**1.0*.55+ .0)
    prof=prof/prof.max()/2
    for sg in (1,-1):
        L=np.array([le(y) for y in ys]);T=np.array([te(y) for y in ys]); ch=T-L
        s=L[:,None]+u[None]*ch[:,None]; t=tc(ys)[:,None]*ch[:,None]*prof[None]*sg
        Yg=np.broadcast_to(ys[:,None],s.shape); 
        if vert is None: G=np.stack([S0-s,Yg,z0+dz*(Yg-ys[0])+t],-1); fl=sg>0
        else: G=np.stack([S0-s,vert+t,Yg],-1); fl=sg<0
        out.append(grid(G,mat,fl))
    # tapa de punta
    L,T=le(ys[-1]),te(ys[-1]); s=L+u*(T-L); t=tc(ys)[-1]*(T-L)*prof
    if vert is None: z=z0+dz*(ys[-1]-ys[0]); G=np.stack([np.stack([S0-s,0*s+ys[-1],z+t],-1),np.stack([S0-s,0*s+ys[-1],z-t],-1)])
    else: G=np.stack([np.stack([S0-s,vert+t,0*s+ys[-1]],-1),np.stack([S0-s,vert-t,0*s+ys[-1]],-1)])
    out.append(grid(G,mat,True))
    return out
def rev(prof,c,mat,n=28,flip=False,petal=0):
    """revolucion alrededor de X; prof=[(s,r)]"""
    a=np.linspace(0,2*np.pi,n+1); s=np.array([p[0] for p in prof]);r=np.array([p[1] for p in prof])
    R=r[:,None]*(1+petal*np.abs(np.sin(a*7.5))[None])
    G=np.stack([np.broadcast_to(S0-s[:,None],R.shape),c[0]+R*np.cos(a),c[1]+R*np.sin(a)],-1)
    return grid(G,mat,flip)
def mir(m): 
    P,N,F,k=m; return P*[1,-1,1],N*[1,-1,1],F[:,::-1],k
def fin(s0,s1,r0,r1,c,ang,sw,mat,th=.012):
    d=np.array([np.cos(ang),np.sin(ang)]);n=np.array([-d[1],d[0]]);o=[]
    for sg in(1,-1):
        G=np.array([[[S0-s0,*(c+d*r0+n*th*sg)],[S0-s1,*(c+d*r0+n*th*sg)]],[[S0-s0-sw,*(c+d*r1+n*th*.3*sg)],[S0-s1,*(c+d*r1+n*th*.3*sg)]]])
        o.append(grid(G,mat,sg>0))
    return o
def missile(s,c,L,r,mat,fw,rw):
    c=np.array(c,float); o=[rev([(s,.004),(s+.12,r*.45),(s+.3,r*.8),(s+.5,r),(s+L,r),(s+L+.01,r*.7),(s+L+.01,.0)],c,mat,20)]
    for k in range(4):
        a=np.pi/4+k*np.pi/2
        o+=fin(s+L*.42,s+L*.60,r,r+fw,c,a,.3,mat); o+=fin(s+L*.88,s+L*.985,r,r+rw,c,a,.2,mat)
    return o
def build():
    M=[body()]; H=[]
    ys=np.r_[np.linspace(1.7,5.7,26),np.linspace(5.75,6.52,8)]
    le=lambda y: 7.95+(y-1.75)*1.0 if y<=5.72 else 11.92+(y-5.72)*1.75
    te=lambda y: 14.55-(y-1.75)*.07
    H+=surf(le,te,ys,.30,-.017,lambda y:np.interp(y,[1.7,6.5],[.062,.034]))
    ys=np.r_[np.linspace(1.85,3.18,8),np.linspace(3.2,4.32,10)]
    H+=surf(lambda y:(15.35+(y-1.85)*1.15 if y<3.19 else 16.45+(y-3.19)*1.22),lambda y:18.35+(y-1.85)*.42 if y<4.2 else 19.3-(y-4.2)*1.2,ys,.02,0,lambda y:0*y+.035)
    zs=np.linspace(.25,3.45,22)
    H+=surf(lambda z:13.75+(z-.25)*.76,lambda z:17.15+(z-.25)*.18,zs,0,0,lambda z:0*z+.045,0,1.72)
    H.append(rev([(15.9,.01),(16.05,.07),(16.3,.095),(17.5,.095),(17.8,.05),(17.85,.0)],(1.72,3.47),0,16))
    # toberas: petalos, garganta y llama
    c=(.72,-.145)
    H.append(rev([(17.25,.555),(17.5,.56),(17.55,.535),(17.9,.515),(18.3,.46),(18.55,.425),(18.56,.40)],c,2,60,False,.022))
    H.append(rev([(18.56,.40),(18.2,.41),(17.8,.44),(17.2,.40),(17.15,.0)],c,3,40))
    # pilones y armas
    def pyl(y,s0,s1,z0,z1,t=.07):
        return surf(lambda z:s0+(z1-z)*.0+(z-z0)*-.0+abs(z-z1)*.5,lambda z:s1-abs(z-z1)*.15,np.linspace(z1,z0,4),0,0,lambda z:0*z+t/(s1-s0),0,y)
    H+=pyl(3.15,10.3,13.2,-.42,.25)
    for dy in(.34,-.34): H+=missile(10.3,(3.15+dy,-.12),3.0,.068,4,.14,.24)
    H+=missile(7.35,(1.72,-1.02),3.6,.092,4,.20,.18); H+=missile(11.4,(1.66,-.90),3.6,.092,4,.20,.18)
    for m in H: M+= [m,mir(m)]
    M.append(rev([(7.0,.01),(7.2,.12),(7.7,.27),(8.6,.40),(9.6,.42),(11.6,.42),(12.8,.32),(13.6,.15),(13.9,.01)],(0,-1.36),0,40))
    M+=surf(lambda z:8.9,lambda z:11.9,np.linspace(-.6,-1.05,4),0,0,lambda z:0*z+.05,0,0.)
    M.append(rev([(-.55,.008),(-.1,.02),(.1,.03)],(0,-.22),2,8))
    P=[];N=[];F=[];K=[];o=0
    for p,n,f,k in M: P.append(p);N.append(n);F.append(f+o);K.append(k);o+=len(p)
    P=np.concatenate(P);N=np.concatenate(N);F=np.concatenate(F);K=np.concatenate(K)
    return P.astype('f4'),N.astype('f4'),F.astype('i4'),K.astype('f4')
if __name__=='__main__':
    P,N,F,K=build(); print(P.shape,F.shape,P.min(0),P.max(0)); np.savez('jet.npz',P=P,N=N,F=F,K=K)

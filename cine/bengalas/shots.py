"""Una toma por frase del guion cine-bengalas."""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import os
def sun(az,el):a,e=np.radians(az),np.radians(el);return np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)])
def sm(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def nz(v):return v/np.linalg.norm(v)
def rotm(f,roll):
    f=nz(np.asarray(f,float));l=nz(np.cross([0,0,1.],f));u=np.cross(f,l);c,s=np.cos(roll),np.sin(roll);return np.stack([f,l*c-u*s,u*c+l*s],1)
V=250.;DP=(.006,.085,.125);A0=np.array([0,0,1250.])
def jetf(roll=lambda t:0.,yaw=lambda t:0.,pit=lambda t:.03,side=lambda t:0.,up=lambda t:0.,v=V):
    def f(t):h=yaw(t);p=pit(t);return A0+[v*t,side(t),up(t)+.4*np.sin(t*1.9)],rotm([np.cos(h)*np.cos(p),np.sin(h)*np.cos(p),np.sin(p)],roll(t))
    return f
def flare(s,a,ag):
    p,m=s['jet'](a[0]);kd=s.get('kd',1.15);return p+m@np.array([-5.5,np.sign(a[1])*1.2,-.9])+m@np.array([s.get('Vj',250.)+a[3],a[1],a[2]])*(1-np.exp(-kd*ag))/kd+np.array([0,0,-2.9*ag*ag])
def salva(t0,n,dt,seed=1,y=(7,20),z=(-26,-14)):
    g=np.random.default_rng(seed);return np.array([[t0+i*dt,s*g.uniform(*y),g.uniform(*z),g.uniform(-8,8)] for i in range(n) for s in(-1,1)],'f4')
sh_=lambda t,k:k*np.array([np.sin(t*7.1)+.6*np.sin(t*15.3),np.sin(t*6.3+1)+.6*np.sin(t*13.1),np.sin(t*8.7+2)])
FD=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../engine/fonts/LiberationSans-Bold.ttf'),'/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf','/home/claude/faceless-render/engine/fonts/LiberationSans-Bold.ttf']
FT=lambda s:ImageFont.truetype(next(f for f in FD if os.path.exists(f)),s)
def txt(im,xy,s,size,col,anchor='mm'):
    I=Image.fromarray(im);d=ImageDraw.Draw(I);d.text(xy,s,font=FT(size),fill=col,anchor=anchor,stroke_width=3,stroke_fill=(10,8,20));im[:]=np.asarray(I)
def marco(im,c,r,col,w=4):
    x,y=c
    for sx in(-1,1):
        for sy in(-1,1):cv2.line(im,(x+sx*r,y+sy*r),(x+sx*int(r*.55),y+sy*r),col,w,cv2.LINE_AA);cv2.line(im,(x+sx*r,y+sy*r),(x+sx*r,y+sy*int(r*.55)),col,w,cv2.LINE_AA)
def cruz(im,col=(190,230,210)):
    H,W=im.shape[:2];x,y=W//2,H//2
    for a,b in((60,150),(-150,-60)):cv2.line(im,(x+a,y),(x+b,y),col,2,cv2.LINE_AA);cv2.line(im,(x,y+a),(x,y+b),col,2,cv2.LINE_AA)
    cv2.circle(im,(x,y),330,col,2,cv2.LINE_AA)
    for k in range(36):a=k*np.pi/18;r=330;q=22 if k%9==0 else 10;cv2.line(im,(int(x+r*np.cos(a)),int(y+r*np.sin(a))),(int(x+(r-q)*np.cos(a)),int(y+(r-q)*np.sin(a))),col,2,cv2.LINE_AA)
def caza(t):   # sobre el hombro del misil
    j=jetf(roll=lambda t:-.35*np.sin(t*1.1+.3)-.9*sm(2.2,3.4,t),side=lambda t:3*np.sin(t*1.1),yaw=lambda t:.03*np.sin(t))
    def m(t):
        d=56-7*t;p=A0+[V*t-d,4.5*np.sin(t*1.3+.6)*.5-1.5,-7+1.4*np.sin(t*1.7)];q=j(t)[0]-p;return p,rotm(q+np.array([0,5*np.sin(t*2.1),2.5*np.cos(t*2.6)]),t*.9)
    p,_=m(t);q,_=j(t);e=p+np.array([-3.7+.15*t,-1.35,.95])+sh_(t,.018)
    return dict(jet=j,mis=m,eye=e,tgt=p+np.array([14,1.7,1.5]),fov=58,roll=np.radians(-8+2*t),sun=sun(-115,30),FL=salva(1.95,5,.16,3),camV=(V,0,0),AB=1.,g=.5*sm(2.2,3,t),amp=1.,deep=DP,r0=60.,near=.12,ex=.50,shC=p,shR=6,ha=.9,smk=.9,burn=2.6)
def shot(i,t):
    if i==0:return caza(t)
    if i==10:return caza(t-39/24)
    if i in(1,6):   # subjetiva del misil: vision termica
        far=1 if i==1 else 0
        j=jetf(roll=lambda t:.25*np.sin(t*1.2)-(0 if far else 1.05*sm(.3,1.4,t)),side=lambda t:0 if far else 16*sm(.5,3,t),up=lambda t:4*np.sin(t*.8)*(1 if far else 2.4))
        d=(82-15*t) if far else 62-5*t;q=j(t)[0];lag=np.array([0,1.6*np.sin(t*2.7),1.2*np.sin(t*3.4+1)]);e=A0+[V*t-d,-3,-7]+sh_(t,.12);FL=None if far else salva(-.1,9,.20,7,(8,24),(-20,-4))
        s=dict(jet=j,IR=1.,FL=FL,AB=1. if far else .25,eye=e,camV=(V,0,0),fov=31 if far else 34,near=1.,burn=3.2,kd=.8)
        if far:
            s['tgt']=q+lag
            def hud(im,px,t):
                cruz(im);x,y=px(j(t)[0]+j(t)[1]@np.array([-8,0,0]));r=int(170-60*sm(.3,1.1,t));k=t>1.15;marco(im,(x,y),r,(120,255,150) if k else (255,235,170),5);txt(im,(x,y+r+48),'CALOR',44,(255,240,190))
        else:
            a=FL[5];tr=lambda t:flare(s,FL[4],max(t-FL[4][0],0)) if t>.9 else q
            f1=flare(s,FL[4],max(t-FL[4][0],0.));s['tgt']=q*(1-sm(.9,1.7,t))+f1*sm(.9,1.7,t)+lag
            def hud(im,px,t):
                cruz(im);g=np.random.default_rng(int(t*9));vis=[k for k in range(len(FL)) if .1<t-FL[k][0]<3];
                if t<.8 or not vis:marco(im,px(q),130,(255,235,170),5);return
                for k in vis[:9]:
                    x,y=px(flare(s,FL[k],t-FL[k][0]))
                    if 0<x<im.shape[1] and 0<y<im.shape[0]:marco(im,(x,y),46,(255,235,170),3)
                k=vis[g.integers(len(vis))] if t<1.75 else 4;x,y=px(flare(s,FL[k],t-FL[k][0]));marco(im,(x,y),110,(255,120,90),5);txt(im,(im.shape[1]//2,1370),'¿CUÁL ES?',62,(255,220,170))
        s['hud']=hud;return s
    if i==2:   # plano medio corto del piloto, plano holandes
        j=jetf(roll=lambda t:.10*np.sin(t*2)-.55*sm(1.3,2.3,t));p,m=j(t);b=max(0,np.sin(t*13))**.5;L=lambda v:p+m@np.array(v,float)
        return dict(jet=j,pil=True,alarm=b*1.0,eye=L([7.35-.28*t,-1.42+.12*t,1.62]),tgt=L([4.62,.02,.93]),fov=28,roll=np.radians(13-3*t),sun=sun(-52,40),AB=1.,camV=(V,0,0),near=.1,ex=.56,shC=p,shR=8,r0=60.,deep=DP,ha=.9)
    if i==3:   # inserto: salen las bengalas del vientre
        j=jetf(roll=lambda t:-.12);p,m=j(t);L=lambda v:p+m@np.array(v,float);return dict(jet=j,eye=L([-18.5-1.*t,-4.6,-5.4])+sh_(t,.05),tgt=L([-4.6,.4,-1.3]),fov=52,roll=np.radians(-10),sun=sun(-100,24),FL=salva(.04,6,.22,5,(6,16),(-24,-14)),AB=1.,camV=(V,0,0),near=.2,ex=.36,r0=60.,deep=DP,kd=.55,burn=2.5,g=.2,ha=.9)
    if i==4:   # primer plano de una bengala ardiendo
        j=jetf(roll=lambda t:-.9*sm(-.4,1.2,t),side=lambda t:-7*np.maximum(t+.2,0)**1.6,yaw=lambda t:-.10*sm(-.2,2,t));FL=np.array([[-.30,7,-9,0],[-.62,-9,-13,3],[-.46,-6,-10,-4],[-.12,10,-12,2],[.06,-8,-11,0],[.25,8,-12,-3]],'f4');s=dict(jet=j,FL=FL,Vj=250.,kd=.42,burn=9.)
        f=flare(s,FL[0],t+.30);v=(flare(s,FL[0],t+.31)-f)/.01;s.update(eye=f+np.array([-3.6-.35*t,-3.1+.5*t,1.1+.1*t]),tgt=f+np.array([3.2,2.0,1.35]),fov=50,roll=np.radians(6),sun=sun(-120,26),AB=1.,camV=tuple(v),near=.15,ex=.42,r0=60.,deep=DP,ha=.9);return s
    if i==5:   # cenital: el quiebre y la potencia que baja
        yw=lambda t:-.62*np.maximum(t-.7,0)**1.35*.55;pos={}
        def j(t):
            tt=np.linspace(0,t,40) if t!=0 else np.zeros(2);y=np.array([yw(x) for x in tt]);d=np.trapezoid(np.c_[np.cos(y),np.sin(y)],tt,axis=0)*V if t!=0 else np.zeros(2);return A0+[d[0],d[1],0],rotm([np.cos(yw(t)),np.sin(yw(t)),.05],1.08*sm(.6,1.5,t))
        p,m=j(t);k=sm(0,3.4,t);return dict(jet=j,eye=p+m[:,0]*[-16-14*k,-16-14*k,0]+[0,6,50+38*k],tgt=p+m[:,0]*[-7-9*k,-7-9*k,0],fov=44,roll=np.radians(20-12*k),sun=sun(-60,42),FL=salva(-.25,10,.17,9),AB=1.-.97*sm(1.9,2.7,t),g=1.1*sm(.7,1.4,t),camV=(V*np.cos(yw(t)),V*np.sin(yw(t)),0),near=1.,ex=.50,r0=80.,deep=DP,ha=3.15,burn=3.0)
    if i==7:   # plano general, holandes: el misil se va con la bengala
        j=jetf(roll=lambda t:-1.0,side=lambda t:-16*np.maximum(t+.3,0)**1.5,up=lambda t:10*np.maximum(t+.2,0)**1.4,yaw=lambda t:-.2,pit=lambda t:.12);FL=salva(-1.1,6,.20,4,(6,14),(-16,-8));s=dict(jet=j,FL=FL,Vj=250.,kd=.55,burn=5.);h=np.array(flare(s,FL[4],.62-FL[4][0]));xp=(*h,.62)
        v=np.array([225.,14,-10])
        def mm(t):q=h+v*0+np.array([(t-.62)*74,(t-.62)*-9,(t-.62)*-7+9*(t-.62)**2]);return (q if t<.62 else q+np.array([0,0,-9e3])),rotm([1,-.10,-.10],t)
        c0=h+np.array([(t-.62)*150 if t<.62 else 5*(1-np.exp(-(t-.62)*30)),0,0])*.35;s.update(mis=mm if t<.62 else None,xp=xp,ns=12,eye=c0+[-25,-23,-6],tgt=c0+[-1,0,3.2],fov=54,roll=np.radians(12-5*t),sun=sun(-128,28),AB=.9,camV=(150 if t<.62 else 0,0,0),near=.5,ex=.47,r0=60.,deep=DP,ha=.9,smk=.7);return s
    if i==8:   # buscador moderno: ve la forma
        j=jetf(roll=lambda t:-.75+.35*np.sin(t*.9),up=lambda t:2*np.sin(t));p,m=j(t);FL=salva(-.5,11,.30,12,(9,19),(-15,5));s=dict(jet=j,IR=1.,FL=FL,Vj=243.,AB=.45,eye=p+[-37+3.5*t,-22,27],camV=(V,0,0),tgt=p+[-3.0,0.,-.6],fov=45,near=1.,kd=.10,burn=2.1)
        def hud(im,px,t):
            q=[px(p+m@np.array(v,float)) for v in((9.7,0,0),(-4,6.5,.2),(-4,-6.5,.2),(-9,2.5,.5),(-9,-2.5,.5),(-8,1.8,3.2),(-8,-1.8,3.2))];x=[a for a,_ in q];y=[b for _,b in q];k=sm(.3,1.2,t);a,b,c_,d=min(x)-30,min(y)-30,max(x)+30,max(y)+30;col=(120,255,150)
            for u,v,sx,sy in((a,b,1,1),(c_,b,-1,1),(a,d,1,-1),(c_,d,-1,-1)):cv2.line(im,(u,v),(u+sx*70,v),col,6,cv2.LINE_AA);cv2.line(im,(u,v),(u,v+sy*70),col,6,cv2.LINE_AA)
            if t>.9:txt(im,((a+c_)//2,b-46),'AVIÓN',58,col)
            n=0
            for f in FL:
                ag=t-f[0]
                if .12<ag<2.0:
                    X,Y=px(flare(s,f,ag))
                    if 40<X<1040 and 300<Y<1850 and not(a<X<c_ and b<Y<d):
                        cv2.line(im,(X-34,Y-34),(X+34,Y+34),(255,90,80),5,cv2.LINE_AA);cv2.line(im,(X-34,Y+34),(X+34,Y-34),(255,90,80),5,cv2.LINE_AA)
                        if n==0 and t>1.3:txt(im,(min(max(X,150),930),Y+66),'BENGALA',40,(255,140,120))
                        n+=1
        s['hud']=hud;return s
    if i==9:   # contrapicado frontal: salva completa
        j=jetf(roll=lambda t:-.18+.12*t,up=lambda t:5*t,pit=lambda t:.10);p,m=j(t);return dict(jet=j,eye=p+[31-3.5*t,-13+1.5*t,-9.5]+sh_(t,.06),tgt=p+[-5,1.5,-1.5],fov=50,roll=np.radians(-9+3*t),sun=sun(-58,13),FL=salva(-.9,14,.20,21,(10,34),(-20,10)),AB=1.,camV=(V,0,0),near=.5,ex=.48,r0=60.,deep=DP,ha=.9,g=.6,kd=1.0,burn=3.2)

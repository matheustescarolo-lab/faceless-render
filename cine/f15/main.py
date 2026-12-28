import moderngl as mg,numpy as np,cv2,sys,time,subprocess,os
import sh
W,H=1920,1080;FPS=30;DUR=15.;NF=int(DUR*FPS)
c=mg.create_standalone_context(backend='egl',require=430)
def prog(v,f):return c.program(vertex_shader=v,fragment_shader=f)
def U(p,**k):
    for n,v in k.items():
        if n in p:
            if isinstance(v,np.ndarray):p[n].write(v.astype('f4').tobytes())
            else:p[n].value=v
buf=lambda a:c.buffer(np.ascontiguousarray(a).tobytes())
def tex(size,ncomp,data=None,dt='f2',mip=False,rep=False):
    t=c.texture(size,ncomp,data,dtype=dt);t.repeat_x=t.repeat_y=rep;t.filter=(mg.LINEAR,mg.LINEAR)
    if mip:t.build_mipmaps();t.filter=(mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR)
    return t
# ---- curva de vuelo
def sm(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*x*(x*(x*6-15)+10)
def norm(v):return v/np.linalg.norm(v)
SUN=norm(np.array([np.sin(np.radians(118))*np.cos(np.radians(33)),np.cos(np.radians(118))*np.cos(np.radians(33)),np.sin(np.radians(33))]))
HD=np.radians(37.5);V=330.
def roll(t):
    r=np.pi*sm(2.3,3.7,t)+np.pi*sm(4.5,6.0,t)          # primer tonel: se detiene invertido (panza)
    r+= -np.radians(68)*sm(7.2,8.1,t)+np.radians(68)*sm(9.0,9.8,t)   # banqueo
    r+= -2*np.pi*sm(9.9,12.3,t)
    return r+.03*np.sin(t*1.7)+.012*np.sin(t*4.1)
def gload(t):return .12+.9*sm(7.2,8.0,t)*(1-sm(8.9,9.7,t))+.5*sm(2.4,3.0,t)*(1-sm(5.4,6,t))+.55*sm(10,10.7,t)*(1-sm(11.8,12.4,t))
def AB(t):return .62+.38*sm(6.2,6.9,t)*(1-sm(9.2,9.8,t)*.5)+.19*sm(12.2,12.9,t)
def jet(t):
    hd=HD-.05*np.sin(t*.33)+.10*sm(7.4,9.6,t)
    p=np.array([-3900+V*(t*np.cos(HD))-.0,-2720+V*t*np.sin(HD),1090+6*np.sin(t*.8)+10*sm(7.4,9,t)])
    pi=.045+.02*np.sin(t*.9)+.05*gload(t);r=roll(t)
    f=np.array([np.cos(hd)*np.cos(pi),np.sin(hd)*np.cos(pi),np.sin(pi)]);l=norm(np.cross([0,0,1],f));u=np.cross(f,l)
    cr,s=np.cos(r),np.sin(r);l2=l*cr-u*s;u2=u*cr+l*s     # r>0: ala izquierda baja->gira
    return p,np.stack([f,l2,u2],1)
K=np.array([ # t, azimut (0=detras, + hacia la derecha), elevacion, distancia, mira adelante
[-1,8,80,37,1.5],[0,8,78,37,1.5],[2.5,20,66,35,1],[4.2,34,56,31,0],[6,22,50,33,1],[7.6,-10,44,35,2],[9,-34,40,33,1],[10.6,-20,38,37,1],[12.4,4,27,39,3],[14,9,17,40,5],[15.2,10,15,41,6],[17,10,15,41,6]],float)
from scipy.interpolate import PchipInterpolator
KI=PchipInterpolator(K[:,0],K[:,1:])
def look(e,t,up):
    f=norm(t-e);r=norm(np.cross(f,up));u=np.cross(r,f);m=np.eye(4);m[0,:3]=r;m[1,:3]=u;m[2,:3]=-f;m[:3,3]=-m[:3,:3]@e;return m
def proj(fy,a,n,f):
    t=1/np.tan(fy/2);return np.array([[t/a,0,0,0],[0,t,0,0],[0,0,(f+n)/(n-f),2*f*n/(n-f)],[0,0,-1,0]])
def cam(t):
    az,el,di,la=KI(t);az=np.radians(az);el=np.radians(el);p,_=jet(t)
    h=HD+.02;b=-np.array([np.cos(h+az),np.sin(h+az),0]);sh_=np.array([np.sin(t*7.1)+.6*np.sin(t*17.3),np.sin(t*6.3+1)+.6*np.sin(t*15.1),np.sin(t*8.7+2)])*.028*(1+1.2*gload(t))
    e=p+(b*np.cos(el)+np.array([0,0,np.sin(el)]))*di+sh_
    tg=p+np.array([np.cos(HD),np.sin(HD),0])*la+np.array([0,0,-.3])+np.array([.5*np.sin(t*.9),.6*np.sin(t*.7),0])+sh_*1.5
    if t>11: tg=tg+np.array([0,0,1.])*1.5*sm(11.5,14,t)
    up=norm(np.array([np.cos(HD),np.sin(HD),0])*np.sin(el)+np.array([0,0,1])*np.cos(el));return e,tg,up
FY=np.radians(41)
# ---- recursos
d=np.load('jet.npz')
jp=prog(sh.JV,sh.JF);nv=len(d['P'])
sp=prog('#version 430\nin vec3 P;uniform mat4 SM;void main(){gl_Position=SM*vec4(P,1);}','#version 430\nvoid main(){}')
jb=[buf(d['P']),buf(d['N']),buf(d['K'])];ib=buf(d['F'])
ST=c.depth_texture((2048,2048));ST.compare_func='<=';ST.filter=(mg.LINEAR,mg.LINEAR);sf=c.framebuffer(depth_attachment=ST);svao=c.vertex_array(sp,[(jb[0],'3f','P')],ib)
def smat(dr):
    dr=norm(dr);up=np.array([1.,0,0]) if abs(dr[0])<.9 else np.array([0,1.,0]);v=look(dr*20,np.zeros(3),up);R=10.6;return np.diag([1/R,1/R,-1/16.,1])@np.array([[1,0,0,0],[0,1,0,0],[0,0,1,20],[0,0,0,1.]])@v
def ao():
    if os.path.exists('ao.npy'):return np.load('ao.npy')
    P=np.c_[d['P'],np.ones(nv)];N=d['N'];s=np.zeros(nv);w=np.zeros(nv);rg=np.random.default_rng(1);n=140
    fb=c.framebuffer(depth_attachment=c.depth_texture((1024,1024)))
    for i in range(n):
        z=1-2*(i+.5)/n;a=i*2.39996;dr=np.array([np.sqrt(1-z*z)*np.cos(a),np.sqrt(1-z*z)*np.sin(a),z]);M=smat(dr);fb.use();c.viewport=(0,0,1024,1024);fb.clear(depth=1.);c.enable(mg.DEPTH_TEST);U(sp,SM=M.T);svao.render()
        D=np.frombuffer(fb.depth_attachment.read(),'f4').reshape(1024,1024);q=(P@M.T)[:,:3]*.5+.5;x=np.clip((q[:,0]*1024).astype(int),0,1023);y=np.clip((q[:,1]*1024).astype(int),0,1023)
        k=np.maximum(N@dr,0);s+=k*(q[:,2]-.0035<D[y,x]);w+=k
    a=(s/np.maximum(w,1e-6)).astype('f4');np.save('ao.npy',a);return a
jv=c.vertex_array(jp,[(jb[0],'3f','P'),(jb[1],'3f','N'),(jb[2],'f','K'),(buf(ao()),'f','AO')],ib)
TX={}
for n in('top','bot','side'):
    a=np.load(f'tex_{n}.npy');TX[n]=tex((a.shape[1],a.shape[0]),4,a.tobytes(),'f1',True)
n3=c.texture3d((128,)*3,4,dtype='f2');cs=c.compute_shader(sh.NOISE);cs['Nn'].value=128;n3.bind_to_image(0,False,True);cs.run(16,16,128);c.memory_barrier();n3.filter=(mg.LINEAR,mg.LINEAR);n3.repeat_x=n3.repeat_y=n3.repeat_z=True
n3m=c.texture3d((128,)*3,4,dtype='f2',data=n3.read());n3m.build_mipmaps();n3m.filter=(mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR);n3m.repeat_x=n3m.repeat_y=n3m.repeat_z=True
w=np.load('world.npz');N_=w['G'].shape[0];GM=tex((N_,N_),2,w['G'].tobytes(),'f4');LU=tex((N_,N_),4,w['LU'].tobytes(),'f1',True)
MR=(-11.,-9.,24.,0.)
v=np.load('mesh.npz')['V'];ny,nx=v.shape[:2];i=np.arange(nx*ny).reshape(ny,nx);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);gi=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]).astype('i4')
gp=prog(sh.GV,sh.GF);gv=c.vertex_array(gp,[(buf(v.reshape(-1,3)),'3f','P')],buf(gi))
cp=[];cn=[]
for ax,sg in((0,1),(0,-1),(1,1),(1,-1),(2,1)):
    a=np.zeros(3);a[ax]=sg;o=[k for k in range(3) if k!=ax];qd=[]
    for x,y in((-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)):
        p=np.zeros(3);p[ax]=sg;p[o[0]]=x;p[o[1]]=y;p[2]=p[2]*.5+.5;qd.append(p)
    cp+=qd;cn+=[a]*6
bp=prog(sh.BV,sh.BF);IN=np.concatenate([w['B'],w['O']]).astype('f4')
bv=c.vertex_array(bp,[(buf(np.array(cp,'f4')),'3f','P'),(buf(np.array(cn,'f4')),'3f','N'),(IB:=buf(IN),'4f 4f f/i','A','B','C')]);NB=len(IN)
WK=w['W'];wk=np.zeros((24,4),'f4');wk2=np.zeros((24,4),'f4')
for k,r in enumerate(WK[:24]):wk[k]=[r[0],r[1],np.cos(r[2]),np.sin(r[2])];wk2[k,:2]=[r[3],r[4]]
# olas Gerstner periodicas en 512 m
rg=np.random.default_rng(5);OS=1024;wv=np.zeros((64,4),'f4');wd=np.radians(205)
for k in range(56):
    lam=np.geomspace(75,1.9,56)[k]*rg.uniform(.9,1.1);a=wd+rg.normal(0,.55);kv=np.round(np.array([np.cos(a),np.sin(a)])*512/lam)
    if not kv.any():kv[0]=1
    kv=kv*2*np.pi/512;kl=np.linalg.norm(kv);wv[k]=[*kv,.030/kl*(1.2 if lam<25 else .75),np.sqrt(9.81*kl)]
OC=tex((OS,OS),4,None,'f2',True,True);OC.anisotropy=1;oc=c.compute_shader(sh.GER);oc['W'].write(wv.tobytes());oc['NW'].value=56;oc['M'].value=OS;oc['SZ'].value=512.
# transformaciones del avion a 120 Hz para las particulas
tt=np.arange(-2,DUR+1,1/120.);TR=np.zeros((4,len(tt),4),'f4')
for k,t in enumerate(tt):
    p,m=jet(t);TR[0,k,:3]=p;TR[1:,k,:3]=m.T
trt=c.texture((len(tt),4),4,TR.tobytes(),dtype='f4');trt.filter=(mg.LINEAR,mg.LINEAR);trt.repeat_x=False
FL=np.zeros((24,4),'f4');k=0
for i in range(12):
    for s in(-1,1):FL[k]=[10.15+i*.15,s*rg.uniform(7,20),rg.uniform(-26,-14),rg.uniform(-8,8)];k+=1
e=c.vertex_array(prog(sh.FS,'#version 430\nout vec4 o;void main(){o=vec4(0);}'),[])
P={n:prog(sh.FS,f) for n,f in dict(sky=sh.SKF,cl=sh.CF,co=sh.COMP,dn=sh.DN,up=sh.UP,tm=sh.TM).items()};VA={n:c.vertex_array(p,[]) for n,p in P.items()}
qp=prog(sh.QV,sh.QF);qv=c.vertex_array(qp,[])
pp=prog(sh.PV,sh.PF);bx=np.array(cp+[[a,b,0] for a,b in((-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1))],float);bxv=[]
for y in(-.72,.72):
    b=bx.copy();b[:,0]=-8.80-(1-(b[:,0]*.5+.5))*12.;b[:,1]=y+b[:,1]*.8;b[:,2]=-.945+b[:,2]*1.6;bxv.append((y,c.vertex_array(pp,[(buf(b.astype('f4')),'3f','P')])))
RT=lambda w_,h_,n=1,dep=False:c.framebuffer([tex((w_,h_),4) for _ in range(n)],c.depth_renderbuffer((w_,h_)) if dep else None)
Fb=RT(W,H,1,True);Fc=RT(W//2,H//2,2);Fj=RT(W,H,1,True);AC={n:RT(*s) for n,s in dict(b=(W,H),cb=(W//2,H//2),cf=(W//2,H//2),j=(W,H)).items()}
add=prog(sh.FS,'#version 430\nin vec2 uv;out vec4 o;uniform sampler2D A;uniform float k;void main(){vec4 v=texture(A,uv);if(any(isnan(v))||any(isinf(v)))v=vec4(0);o=min(v,vec4(600.))*k;}');av=c.vertex_array(add,[])
Fx=RT(W,H);ML=[RT(W>>i,H>>i) for i in range(1,8)];MU=[RT(W>>i,H>>i) for i in range(1,8)];Fo=c.framebuffer([c.texture((W,H),3,dtype='f1')])
def bind(p,**k):
    for u,(n,t) in enumerate(k.items()):
        if n in p:t.use(u);p[n].value=u
def acc(dst,t,k):
    dst.use();c.disable(mg.DEPTH_TEST);c.enable(mg.BLEND);c.blend_func=mg.ONE,mg.ONE;bind(add,A=t);U(add,k=k);av.render(vertices=3);c.disable(mg.BLEND)
hal=lambda i,b:(lambda f:f(f,i))(lambda s,i:0 if i==0 else (i%b)/b+s(s,i//b)/b)
wis=[]
for tq,off,rad in((1.15,(6,-9,-22),70),(6.55,(10,4,3),62),(12.9,(0,-34,-20),85)):
    p,m=jet(tq);wis.append([*(p+np.array(off,float)),rad])
WIS=np.array(wis,'f4')
def frame(fi,NB_=4,NJ=8,NC=2,dbg=False):
    t0=fi/FPS;SHT=.5/FPS;NJ=int(np.clip(8+abs(roll(t0+.01)-roll(t0-.01))/.02*3.2,8,20))
    for f in AC.values():f.clear(0,0,0,0)
    tm=time.time();T_={}
    def cams(t,jx,jy,n,f):
        e_,tg,up=cam(t);PR=proj(FY,W/H,n,f);PR[0,2]=jx*2/W;PR[1,2]=jy*2/H;Vw=look(e_,tg,up);return e_,PR@Vw,Vw
    def com(p,t,e_,M):U(p,VP=M.T,eye=tuple(e_),sun=tuple(SUN),T=float(t))
    OC.bind_to_image(0,False,True);oc['T'].value=t0+20;oc.run(OS//16,OS//16);c.memory_barrier();OC.build_mipmaps();c.memory_barrier()
    e0,M0,_=cams(t0,0,0,200.,140000.);h=np.c_[IN[:,:2],IN[:,2]+IN[:,5]*.5,np.ones(NB)]@M0.T;mr=np.maximum(np.maximum(IN[:,3],IN[:,4]),IN[:,5])*4+60
    ok=(h[:,3]>0)&(np.abs(h[:,0])<h[:,3]+mr)&(np.abs(h[:,1])<h[:,3]+mr*1.6);vi=IN[ok][np.argsort(h[ok,3])];IB.write(vi.tobytes())
    for s in range(NB_):
        t=t0+SHT*((s+.5)/NB_-.5);jx,jy=hal(s+1,2)-.5,hal(s+1,3)-.5;e_,M,_=cams(t,jx,jy,200.,140000.);com(gp,t,e_,M);com(bp,t,e_,M);com(P['sky'],t,e_,M)
        Fb.use();Fb.clear(depth=1.);c.enable(mg.DEPTH_TEST);c.depth_func='<'
        px=2*np.tan(FY/2)/H
        bind(bp,N3=n3);U(bp,px=px);bv.render(instances=len(vi))
        bind(gp,GM=GM,LU=LU,OC=OC,N3=n3);U(gp,MR=MR,px=px,NK=min(len(WK),24),WK=wk,WK2=wk2);gv.render();U(P['sky'],IV=np.linalg.inv(M).T);VA['sky'].render(vertices=3)
        acc(AC['b'],Fb.color_attachments[0],1/NB_)
    if dbg:c.finish();T_['suelo']=time.time()-tm;tm=time.time()
    for s in range(NC):
        t=t0+SHT*((s+.5)/NC-.5);e_,M,_=cams(t,0,0,200.,140000.);p,_=jet(t);com(P['cl'],t,e_,M);Fc.use();c.disable(mg.DEPTH_TEST);bind(P['cl'],N3=n3m)
        U(P['cl'],IV=np.linalg.inv(M).T,tj=float(np.linalg.norm(e_-p)),seed=float((fi*7+s*3)%64),WI=WIS);VA['cl'].render(vertices=3)
        acc(AC['cb'],Fc.color_attachments[0],1/NC);acc(AC['cf'],Fc.color_attachments[1],1/NC)
    if dbg:c.finish();T_['nubes']=time.time()-tm;tm=time.time()
    pj,mj=jet(t0);SM=smat(mj.T@SUN);sf.use();sf.clear(depth=1.);c.enable(mg.DEPTH_TEST);U(sp,SM=SM.T);svao.render()
    for s in range(NJ):
        t=t0+SHT*((s+.5)/NJ-.5);jx,jy=hal(s+1,2)-.5,hal(s+1,3)-.5;e_,M,Vw=cams(t,jx,jy,2.,900.);p,m=jet(t);J=np.eye(4);J[:3,:3]=m;J[:3,3]=p
        # precision: todo relativo a la camara
        Fj.use();Fj.clear(0,0,0,0,depth=1.);c.enable(mg.DEPTH_TEST);com(jp,t,e_,M);bind(jp,TT=TX['top'],TB=TX['bot'],TS=TX['side'],N3=n3,SH=ST)
        # luz de bengala mas cercana
        fl=p*1.;fi_=0.
        for a in FL:
            ag=t-a[0]
            if 0<ag<.6:
                p0,m0=jet(a[0]);x=p0+m0@np.array([-5.5,np.sign(a[1])*1.2,-.9])+m0@np.array([330+a[3],a[1],a[2]])*(1-np.exp(-1.15*ag))/1.15;i_=260/(1+np.linalg.norm(x-p)**2*.02)
                if i_>fi_:fi_=i_;fl=x
        U(jp,J=J.T,SM=SM.T,AB=AB(t),csh=1.,fl=tuple(fl),fli=float(fi_));jv.render()
        c.enable(mg.BLEND);c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA;Fj.depth_mask=False
        com(qp,t,e_,M);bind(qp,TR=trt);U(qp,TN=float(len(tt)),camR=tuple(Vw[0,:3]),camU=tuple(Vw[1,:3]),camV=(330*np.cos(HD),330*np.sin(HD),0.),FL=FL,NF=24)
        def part(mode,n,t0_,rate,life):U(qp,mode=mode,t0=float(t0_),rate=float(rate),life=float(life));qv.render(mg.TRIANGLE_STRIP,vertices=4,instances=n)
        g=float(gload(t));part(0,2*1500,min(1,g*1.3),1500.,1.0);part(1,1400,min(1.,max(g-.25,0)*1.5),1.,.22)
        if t>10.1 and t<15.5:part(3,24*170,170,1.,1.5);part(2,24*260,260,1.,1.);part(4,24,1,1,1)
        le=m.T@(e_-p)
        for y,vv in bxv:
            U(pp,VP=M.T,J=J.T,le=tuple(le),AB=float(AB(t)*(1+.03*np.sin(t*77))),T=float(t),cy=y);bind(pp,N3=n3);c.enable(mg.CULL_FACE);c.disable(mg.CULL_FACE)
            c.blend_func=mg.ONE,mg.ONE;pp_cull(vv,le,y)
        Fj.depth_mask=True;c.disable(mg.BLEND);acc(AC['j'],Fj.color_attachments[0],1/NJ)
    if dbg:c.finish();T_['avion']=time.time()-tm;tm=time.time()
    c.disable(mg.DEPTH_TEST);Fx.use();bind(P['co'],B=AC['b'].color_attachments[0],CB_=AC['cb'].color_attachments[0],CF_=AC['cf'].color_attachments[0],JT=AC['j'].color_attachments[0]);VA['co'].render(vertices=3)
    src=Fx.color_attachments[0]
    for k,f in enumerate(ML):f.use();bind(P['dn'],A=src);U(P['dn'],th=3.2 if k==0 else 0.);VA['dn'].render(vertices=3);src=f.color_attachments[0]
    for k in range(5,-1,-1):MU[k].use();bind(P['up'],A=src,B=ML[k].color_attachments[0]);U(P['up'],k=1.12);VA['up'].render(vertices=3);src=MU[k].color_attachments[0]
    Fo.use();bind(P['tm'],A=Fx.color_attachments[0],BL=src);U(P['tm'],ex=.56,fr=float(fi%97),aspect=W/H);VA['tm'].render(vertices=3)
    im=np.frombuffer(Fo.read(components=3),np.uint8).reshape(H,W,3)[::-1]
    if dbg:T_['post']=time.time()-tm;print(fi,{k:round(v,2) for k,v in T_.items()},flush=True)
    return im
def pp_cull(vv,le,y):
    vv.render();return
    # dibuja una sola cara por pixel: caras traseras de la caja
    c.enable(mg.CULL_FACE);c.cull_face='front';vv.render();c.disable(mg.CULL_FACE)
if __name__=='__main__':
    if sys.argv[1]=='s':
        for f in sys.argv[2:]:cv2.imwrite(f'f{int(f):03d}.jpg',frame(int(f),dbg=True)[:,:,::-1],[1,90])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        for k in range(a,b,30):
            out=f'seg/{k:03d}.mp4'
            if os.path.exists(out):continue
            pr=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv tmp_{k:03d}.mp4',shell=True,stdin=subprocess.PIPE)
            for f in range(k,min(k+30,NF)):pr.stdin.write(frame(f).tobytes())
            pr.stdin.close()
            if pr.wait()==0:os.rename(f'tmp_{k:03d}.mp4',out)
            print(k,time.strftime('%X'),flush=True)

import moderngl as mg,numpy as np,cv2,sys,time,subprocess,os,json
import sh,gl,models,coast
W,H=1080,1920;FPS=24
c=mg.create_standalone_context(backend='egl',require=430)
def prog(v,f):return c.program(vertex_shader=v,fragment_shader=f)
def U(p,**k):
    for n,v in k.items():
        if n in p:
            if isinstance(v,np.ndarray):p[n].write(v.astype('f4').tobytes())
            else:p[n].value=v
buf=lambda a:c.buffer(np.ascontiguousarray(a).tobytes())
def tex(size,n,data=None,dt='f2',mip=False,rep=False):
    t=c.texture(size,n,data,dtype=dt);t.repeat_x=t.repeat_y=rep;t.filter=(mg.LINEAR,mg.LINEAR)
    if mip:t.build_mipmaps();t.filter=(mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR)
    return t
norm=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def sm(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def look(e,t,roll=0):
    f=norm(np.subtract(t,e));up=np.array([0,0,1.]) if abs(f[2])<.995 else np.array([1.,0,0]);r=norm(np.cross(f,up));u=np.cross(r,f);r,u=r*np.cos(roll)+u*np.sin(roll),u*np.cos(roll)-r*np.sin(roll);m=np.eye(4);m[0,:3]=r;m[1,:3]=u;m[2,:3]=-f;m[:3,3]=-m[:3,:3]@np.asarray(e,float);return m
def proj(fy,n,f):t=1/np.tan(fy/2);a=W/H;return np.array([[t/a,0,0,0],[0,t,0,0],[0,0,(f+n)/(n-f),2*f*n/(n-f)],[0,0,-1,0]])
def sun(az,el):a,e=np.radians(az),np.radians(el);return np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)])
# ---- recursos
MESH={}
for k,f in models.ALL.items():v,i=f();MESH[k]=(buf(v),buf(i),v)
mp=prog(gl.MV,gl.MF);spv=gl.MV.replace("out vec3 w,n,q,cl,qn;flat out float k,sd;","vec3 w,n,q,cl,qn;float k,sd;");sp=prog(spv,'#version 430\nvoid main(){}')
IB={k:c.buffer(reserve=48*9000,dynamic=True) for k in MESH};fm='3f 3f 3f f'
VO={};VS={}
for k,(vb,ib,_) in MESH.items():
    VO[k]=c.vertex_array(mp,[(vb,fm,'P','N','C','K'),(IB[k],'4f 4f 4f/i','I0','I1','I2')],ib);VS[k]=c.vertex_array(sp,[(vb,'3f 3x4 3x4 f' if 'K' in sp else '3f 28x','P','K') if 'K' in sp else (vb,'3f 28x','P'),(IB[k],'4f 4f 16x/i','I0','I1')],ib)
def tinte():
    pass
RAD={k:float(np.linalg.norm(v[:,:3],axis=1).max()) for k,(_,_,v) in MESH.items()}
G,MR,TVt,TI=np.zeros((4096,4096),'f4'),(0.,0.,1.,0.),np.zeros((3,3),'f4'),np.array([[0,1,2]],'i4');GM=tex((4096,4096),1,G.tobytes(),'f4');tp=prog(gl.TV,gl.TF);tb=buf(TVt);ti=buf(TI);tv=c.vertex_array(tp,[(tb,'3f','P')],ti);ts=prog('#version 430\nin vec3 P;uniform mat4 VP;void main(){gl_Position=VP*vec4(P,1);}','#version 430\nvoid main(){}');tvs=c.vertex_array(ts,[(tb,'3f','P')],ti)
TOWN={}
na,nr=560,1000;a=np.linspace(-1,1,na);r=np.linspace(0,1,nr);A,R=np.meshgrid(a,r);i=np.arange(na*nr).reshape(nr,na);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
op=prog(gl.OV,gl.OF);ov=c.vertex_array(op,[(buf(np.stack([A,R],-1).astype('f4')),'2f','P')],buf(np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]).astype('i4')))
n3=c.texture3d((128,)*3,4,dtype='f2');cs=c.compute_shader(sh.NOISE);cs['Nn'].value=128;n3.bind_to_image(0,False,True);cs.run(16,16,128);c.memory_barrier();n3.filter=(mg.LINEAR,mg.LINEAR);n3.repeat_x=n3.repeat_y=n3.repeat_z=True
n3m=c.texture3d((128,)*3,4,dtype='f2',data=n3.read());n3m.build_mipmaps();n3m.filter=(mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR);n3m.repeat_x=n3m.repeat_y=n3m.repeat_z=True
def spec(L,lo,hi,st,seed,n=60):
    rg=np.random.default_rng(seed);w=np.zeros((64,4),'f4');wd=.35
    for k in range(n):
        lam=np.geomspace(hi,lo,n)[k]*rg.uniform(.9,1.1);a=wd+rg.normal(0,.6);kv=np.round(np.array([np.cos(a),np.sin(a)])*L/lam)
        if not kv.any():kv[0]=1
        kv=kv*2*np.pi/L;kl=np.linalg.norm(kv);w[k]=[*kv,st/kl,np.sqrt(9.81*kl)]
    return w
OC=tex((1024,1024),4,None,'f2',True,True);OC2=tex((1024,1024),4,None,'f2',True,True);oc=c.compute_shader(sh.GER);oc['M'].value=1024;oc['NW'].value=60;SP=[(OC,512.,spec(512,6,90,.021,5)),(OC2,64.,spec(64,.34,7,.022,8))]
im=np.zeros((1024,256),np.uint8)
for m in range(8):   # calados en metros
    y=1024-int((m+.0)/8*1024);cv2.putText(im,str(6+m),(24,y-8),cv2.FONT_HERSHEY_DUPLEX,2.0 if m<4 else 1.7,255,9,cv2.LINE_AA)
    for j in range(5):cv2.rectangle(im,(170 if j else 150,y-int(j*25.6)-5),(235,y-int(j*25.6)+3),255,-1)
TXT=tex((256,1024),1,im[::-1].tobytes(),'f1',True)
FSQ=lambda f:(lambda p:(p,c.vertex_array(p,[])))(prog(sh.FS,f))
P={k:FSQ(v) for k,v in dict(sky=sh.SKF,cl=gl.CF,cut=gl.CUT,dn=sh.DN,up=sh.UP,tm=sh.TM,add='#version 430\nin vec2 uv;out vec4 o;uniform sampler2D A;uniform float k;void main(){vec4 v=texture(A,uv);if(any(isnan(v))||any(isinf(v)))v=vec4(0);o=min(v,vec4(400.))*k;}',
 co='#version 430\nin vec2 uv;out vec4 o;uniform sampler2D B,CC;void main(){vec2 q=1./vec2(textureSize(CC,0));vec4 s=vec4(0);float ws=0.;for(int i=-2;i<3;i++)for(int j=-2;j<3;j++){float w=exp(-float(i*i+j*j)*.38);s+=texture(CC,uv+vec2(i,j)*q)*w;ws+=w;}s/=ws;o=vec4(texture(B,uv).rgb*(1.-s.a)+s.rgb,1);}').items()}
qp=prog(gl.QV,gl.QF);qv=c.vertex_array(qp,[])
def RT(w,h,dep=None):return c.framebuffer([tex((w,h),4)],dep)
DT=c.depth_texture((W,H));DT.compare_func='';DT.filter=(mg.NEAREST,mg.NEAREST);Fb=RT(W,H,DT);Fa=RT(W,H);Fx=RT(W,H);Fc=c.framebuffer([tex((W//2,H//2),4),tex((W//2,H//2),4)])
ST=c.depth_texture((2048,2048));ST.compare_func='<=';ST.filter=(mg.LINEAR,mg.LINEAR);sf=c.framebuffer(depth_attachment=ST)
ML=[RT(W>>i,H>>i) for i in range(1,8)];MU=[RT(W>>i,H>>i) for i in range(1,8)];Fo=c.framebuffer([c.texture((W,H),3,dtype='f1')])
def bind(p,**k):
    for u,(n,t) in enumerate(k.items()):
        if n in p:t.use(u);p[n].value=u
def fs(n,**k):p,v=P[n];U(p,**k);v.render(vertices=3)
hal=lambda i,b:0 if i==0 else (i%b)/b+hal(i//b,b)/b
BASE=dict(jet=None,mis=None,AB=1.,g=0.,FL=None,camV=(0,0,0),Vj=250.,kd=1.15,burn=3.2,IR=0.,alarm=0.,xp=None,pil=False,hud=None,smk=1.6,roll=0.,fov=45,sun=sun(200,32),lvl=0.,bH=0.,bX=-1e6,bW=10.,bV=0.,bD=0.,bT=0.,bR=0.,bY=0.,amp=1.,land=0.,gl=0.,mud=0.,wet=1.,deep=(.006,.045,.085),inst={},town=False,shR=170.,shC=None,clouds=True,ex=.50,ha=1.0,spray=None,hit=None,near=.3,ns=6,cut=None,wetz=-99.,wl=0.,T0=0.,r0=1.)
import shots
from scipy.spatial.transform import Rotation as Ro
JP=prog(sh.JV,sh.JF);jd=np.load('jet.npz');AOv=np.load('ao.npy');jb=[buf(jd['P']),buf(jd['N']),buf(jd['K'])];jib=buf(jd['F']);jva=c.vertex_array(JP,[(jb[0],'3f','P'),(jb[1],'3f','N'),(jb[2],'f','K'),(buf(AOv),'f','AO')],jib)
jsp=prog('#version 430\nin vec3 P;uniform mat4 SM;void main(){gl_Position=SM*vec4(P,1);}','#version 430\nvoid main(){}');jsv=c.vertex_array(jsp,[(jb[0],'3f','P')],jib);STj=c.depth_texture((2048,2048));STj.compare_func='<=';STj.filter=(mg.LINEAR,mg.LINEAR);sfj=c.framebuffer(depth_attachment=STj)
TXJ={}
for n in('top','bot','side'):a=np.load(f'tex_{n}.npy');TXJ[n]=tex((a.shape[1],a.shape[0]),4,a.tobytes(),'f1',True)
def smat(dr):
    dr=norm(dr);up=np.array([1.,0,0]) if abs(dr[0])<.9 else np.array([0,1.,0]);f=-dr;r=norm(np.cross(f,up));u=np.cross(r,f);v=np.eye(4);v[0,:3]=r;v[1,:3]=u;v[2,:3]=dr;v[:3,3]=-v[:3,:3]@(dr*20);R=10.6;return np.diag([1/R,1/R,-1/16.,1])@np.array([[1,0,0,0],[0,1,0,0],[0,0,1,20],[0,0,0,1.]])@v
jq=prog(sh.QV,sh.QF);jqv=c.vertex_array(jq,[]);pp=prog(sh.PV,sh.PF)
_f=[(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)];_b=[]
for ax in range(3):
    for sg in(-1,1):
        for x,y in _f:p=np.zeros(3);p[ax]=sg;p[(ax+1)%3]=x;p[(ax+2)%3]=y;_b.append(p)
bxv=[]
for y in(-.72,.72):b=np.array(_b);b=np.c_[-8.80-(1-(b[:,0]*.5+.5))*12,y+b[:,1]*.8,-.145+b[:,2]*.8];bxv.append((y,c.vertex_array(pp,[(buf(b.astype('f4')),'3f','P')])))
irb=FSQ(sh.IRB);irt=FSQ(sh.IRT);P['irb']=irb;P['irt']=irt;P['ov']=FSQ('#version 430\nin vec2 uv;out vec4 o;uniform sampler2D A,Q;void main(){vec4 q=texture(Q,uv);o=vec4(texture(A,uv).rgb*(1.-clamp(q.a,0.,1.))+q.rgb,1);}')
Fp=RT(W,H,DT);Fpc=c.framebuffer([Fp.color_attachments[0]]);Fpa=RT(W,H);Fy=RT(W,H);_tr={}
def trt(i,f,key):
    if (i,key) not in _tr:
        tt=np.arange(-3,7,1/120.);A=np.zeros((4,len(tt),4),'f4')
        for k,t in enumerate(tt):p,m=f(t);A[0,k,:3]=p;A[1:,k,:3]=m.T
        x=c.texture((len(tt),4),4,A.tobytes(),dtype='f4');x.filter=(mg.LINEAR,mg.LINEAR);x.repeat_x=x.repeat_y=False;_tr[(i,key)]=(x,len(tt))
    return _tr[(i,key)]
def einst(p,m,s=1.):return [*p,s,*Ro.from_matrix(m).as_euler('xyz'),.5,1,1,1,0]
def frame(i,t,dbg=False,ns=None):
    if i==10:i,t=0,t+-0.08000-1.25000   # bucle: la primera toma en tiempo negativo
    t0=time.time();S0={**BASE,**shots.shot(i,t)};NS=ns or S0['ns'];SHT=.5/FPS;Fa.clear(0,0,0,0);Fpa.clear(0,0,0,0);T=S0['T0']+t
    if S0['cut'] is None:
        for tx,L,w in SP:tx.bind_to_image(0,False,True);oc['W'].write(w.tobytes());oc['T'].value=T+30;oc['SZ'].value=L;oc.run(64,64);c.memory_barrier();tx.build_mipmaps()
        c.memory_barrier();s=S0;inst={}
        if s['town'] and s['land']>.5:inst.update(TOWN)
        e,tg=s['eye'],s['tgt'];VPc=proj(np.radians(s['fov']),s['near'],90000)@look(e,tg,s['roll'])
        for k,v in s['inst'].items():inst[k]=np.concatenate([inst[k],np.array(v,'f4')]) if k in inst else np.array(v,'f4')
        SC=np.array(s['shC'] if s['shC'] is not None else tg,float);RR=s['shR'];cnt={};cntv={}
        for k,v in inst.items():
            R_=RAD[k]*v[:,3];h=np.c_[v[:,:3],np.ones(len(v))]@VPc.T;mg_=R_*3.2+2;ok=(h[:,3]>-R_)&(np.abs(h[:,0])<h[:,3]+mg_)&(np.abs(h[:,1])<h[:,3]+mg_)&(R_/np.maximum(h[:,3],1)>.0006);d=v[:,:3]-SC;d=d-np.outer(d@s['sun'],s['sun']);sd=np.linalg.norm(d,axis=1)<RR+R_
            v1=v[ok];v2=v[sd&~ok];both=np.concatenate([v[ok&sd],v[ok&~sd],v2]).astype('f4');cnt[k]=int(ok.sum());cntv[k]=(int((ok&sd).sum()),len(v2),int(ok.sum()))
            if len(both):IB[k].write(both.tobytes())
        SM=np.diag([1/RR,1/RR,-1/1500.,1])@np.array([[1,0,0,0],[0,1,0,0],[0,0,1,1500],[0,0,0,1.]])@look(SC+s['sun']*1500,SC)
        SM[2]=[*SM[2]];sf.use();sf.clear(depth=1.);c.enable(mg.DEPTH_TEST);U(sp,VP=SM.T,T=T)
        for k,(a_,b_,n_) in cntv.items():
            if a_:VS[k].render(instances=a_)
            if b_:VS[k].render(instances=n_+b_) if n_==a_ else VS[k].render(instances=n_+b_)
        if s['land']>.5:U(ts,VP=SM.T);tvs.render()
    if S0['jet']:
        pj,mj=S0['jet'](t);SMj=smat(mj.T@S0['sun']);sfj.use();sfj.clear(depth=1.);c.enable(mg.DEPTH_TEST);U(jsp,SM=SMj.T);jsv.render()
    for j in range(NS):
        dt=SHT*((j+.5)/NS-.5);s={**BASE,**shots.shot(i,t+dt)};s['inst']=dict(s['inst']);IR=s['IR']
        if s['mis']:s['inst']['missile']=[einst(*s['mis'](t+dt))]
        if s['pil']:p_,m_=s['jet'](t+dt);s['inst']['pilot']=[einst(p_+m_@np.array([4.62,0,.93]),m_)]
        T=s['T0']+t+dt;e=np.array(s['eye'],float);PR=proj(np.radians(s['fov']),s['near'],90000);PR[0,2]=(hal(j+1,2)-.5)*2/W;PR[1,2]=(hal(j+1,3)-.5)*2/H;Vw=look(e,s['tgt'],s['roll']);M=PR@Vw;px=2*np.tan(np.radians(s['fov'])/2)/H
        com=dict(VP=M.T,eye=tuple(e),sun=tuple(s['sun']),T=float(T),px=float(px));mac={k:float(s[k]) for k in('lvl','bH','bX','bW','bV','bD','bT','bR','bY','amp')}
        Fb.use();Fb.clear(0,0,0,0,depth=1.);c.disable(mg.BLEND)
        if s['cut'] is not None:
            c.disable(mg.DEPTH_TEST);p=P['cut'][0];bind(p,N3=n3);iso=np.zeros(16,'f4');q=s['cut']['iso'][:16];iso[:len(q)]=q;U(p,iso=iso,ni=len(q),fx=float(s['cut']['fx']),**com);fs('cut',IV=np.linalg.inv(M).T)
        else:
            c.enable(mg.DEPTH_TEST);c.depth_func='<=';lt=dict(SM=SM.T,clS=1.)
            bind(mp,N3=n3,SH=ST,TXT=TXT);U(mp,IR=float(IR),alarm=float(s['alarm']),wl=float(s['wl']),**com,**mac,**lt)
            if s['inst']:   # solo se mueven las piezas propias de la toma
                for k,v in s['inst'].items():
                    if k in TOWN and s['town'] and s['land']>.5:continue
                    v=np.array(v,'f4');IB[k].write(v.tobytes());cnt[k]=len(v)
            for k,n in cnt.items():
                if n:VO[k].render(instances=n)
            if s['jet']:
                pj,mj=s['jet'](t+dt);Jm=np.eye(4);Jm[:3,:3]=mj;Jm[:3,3]=pj
                fl=pj*1.;fi_=0.
                if s['FL'] is not None:
                    for a in s['FL']:
                        ag=t+dt-a[0]
                        if 0<ag<.8:
                            x=shots.flare(s,a,ag);i_=190/(1+np.linalg.norm(x-pj)**2*.02)
                            if i_>fi_:fi_=i_;fl=x
                bind(JP,TT=TXJ['top'],TB=TXJ['bot'],TS=TXJ['side'],N3=n3,SH=STj);U(JP,J=Jm.T,SM=SMj.T,AB=float(s['AB']),csh=1.,fl=tuple(map(float,fl)),fli=float(fi_),IR=float(IR),alarm=float(s['alarm']),**com);U(JP,pass_=0);jva.render()
            if s['land']>.5 and IR<.5:bind(tp,N3=n3,SH=ST,GM=GM);U(tp,MR=MR,wetz=float(s['wetz']),**com,**mac,**lt);tv.render()
            if IR<.5:
             f=norm(np.subtract(s['tgt'],e));h0=float(np.arctan2(f[1],f[0]));bind(op,N3=n3,SH=ST,OC=OC,OC2=OC2,GM=GM);U(op,MR=MR,C0=(float(e[0]-(0 if s['ha']>3 else f[0]*.5)),float(e[1]-(0 if s['ha']>3 else f[1]*.5))),ha=float(s['ha']),h0=h0,land=s['land'],r0=float(s['r0']),gl=float(s['gl']),mud=float(s['mud']),wet=s['wet'],deep=s['deep'],**com,**mac,**lt);ov.render()
            if IR<.5:bind(P['sky'][0]);U(P['sky'][0],**com);fs('sky',IV=np.linalg.inv(M).T)
            else:bind(P['irb'][0],N3=n3);U(P['irb'][0],**com);fs('irb',IV=np.linalg.inv(M).T)
            Fp.use();Fp.color_mask=(True,)*4;Fp.depth_mask=False;c.clear(0,0,0,0) if False else None;P0=Fpc.use() or Fpc.clear(0,0,0,0);Fp.use();c.enable(mg.DEPTH_TEST);c.enable(mg.BLEND);c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
            if s['jet'] and IR<.5:bind(JP,TT=TXJ['top'],TB=TXJ['bot'],TS=TXJ['side'],N3=n3,SH=STj);U(JP,pass_=1);jva.render()
            if s['jet'] or s['mis']:
                U(jq,camR=tuple(Vw[0,:3]),camU=tuple(Vw[1,:3]),camV=tuple(map(float,s['camV'])),Vj=float(s['Vj']),kd=float(s['kd']),burn=float(s['burn']),sdt=float(SHT/NS),big=2.6 if IR>.5 else 1.,IR=float(IR),**com)
                tj_=trt(i,s['jet'],'j') if s['jet'] else None;tm_=trt(i,s['mis'],'m') if s['mis'] else None;bd={}
                if tj_:bd['TR']=tj_[0];U(jq,TN=float(tj_[1]))
                if tm_:bd['TM']=tm_[0];U(jq,TNm=float(tm_[1]))
                bind(jq,**bd)
                def part(mode,n,t0_=1.,rate=1.,life=1.):U(jq,mode=mode,t0=float(t0_),rate=float(rate),life=float(life));jqv.render(mg.TRIANGLE_STRIP,vertices=4,instances=n)
                if IR<.5:
                    g=float(s['g'])
                    if s['jet'] and g>0:part(0,3000,min(1,g*1.3),1500.,1.);part(1,1400,min(1.,max(g-.25,0)*1.5),1.,.22)
                    if tm_ and s['smk']>0:part(5,1500,1.,1500.,s['smk'])
                if s['FL'] is not None:
                    fl_=np.zeros((32,4),'f4');nf=len(s['FL']);fl_[:nf]=s['FL'];U(jq,FL=fl_,NF=nf)
                    if IR<.5:part(3,nf*150,150,1.,1.6)
                    part(2,nf*220,220,1.,1.);part(4,nf)
                if s['xp'] is not None:U(jq,xp=tuple(map(float,s['xp'])));part(6,900)
            if s['jet'] and s['AB']>.05:
                le=mj.T@(e-pj);c.blend_func=mg.ONE,mg.ONE
                for y,vv in bxv:U(pp,VP=M.T,J=Jm.T,le=tuple(map(float,le)),AB=float(s['AB']*(1+.03*np.sin((t+dt)*77))),T=float(T),cy=y);bind(pp,N3=n3);vv.render()
            Fp.depth_mask=True;Fpa.use();c.disable(mg.DEPTH_TEST);c.blend_func=mg.ONE,mg.ONE;bind(P['add'][0],A=Fp.color_attachments[0]);fs('add',k=1/NS);c.disable(mg.BLEND);Fb.use();c.enable(mg.DEPTH_TEST)
            if s['spray'] or s['hit']:
                c.enable(mg.BLEND);c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA;Fb.depth_mask=False;bind(qp,N3=n3);U(qp,camR=tuple(Vw[0,:3]),camU=tuple(Vw[1,:3]),br=1.,**com,**mac)
                if s['spray']:U(qp,mode=0,yr=tuple(map(float,s['spray'][:2])));qv.render(mg.TRIANGLE_STRIP,vertices=4,instances=int(s['spray'][2]))
                if s['hit']:U(qp,mode=1,hit=tuple(map(float,s['hit'])));qv.render(mg.TRIANGLE_STRIP,vertices=4,instances=2600)
                Fb.depth_mask=True;c.disable(mg.BLEND)
        Fa.use();c.disable(mg.DEPTH_TEST);c.enable(mg.BLEND);c.blend_func=mg.ONE,mg.ONE;bind(P['add'][0],A=Fb.color_attachments[0]);fs('add',k=1/NS);c.disable(mg.BLEND)
    src=Fa.color_attachments[0]
    if S0['clouds'] and S0['cut'] is None and S0['IR']<.5:
        Fc.use();p=P['cl'][0];bind(p,N3=n3m,DT=DT);U(p,**com);fs('cl',IV=np.linalg.inv(M).T,tj=1e6,seed=float(int(t*24)*7%64),WI=np.array([[0,0,-9e5,1.]]*3,'f4'));Fx.use();bind(P['co'][0],B=src,CC=Fc.color_attachments[0]);fs('co');src=Fx.color_attachments[0]
    if S0['cut'] is None:Fy.use();c.disable(mg.DEPTH_TEST);bind(P['ov'][0],A=src,Q=Fpa.color_attachments[0]);fs('ov');src=Fy.color_attachments[0]
    hd=src
    for k,f in enumerate(ML):f.use();bind(P['dn'][0],A=src);fs('dn',th=2.6 if k==0 else 0.);src=f.color_attachments[0]
    for k in range(5,-1,-1):MU[k].use();bind(P['up'][0],A=src,B=ML[k].color_attachments[0]);fs('up',k=1.1);src=MU[k].color_attachments[0]
    Fo.use();q_='irt' if S0['IR']>.5 else 'tm';bind(P[q_][0],A=hd,BL=src);fs(q_,ex=float(S0['ex']),fr=float(int(t*FPS)%97),aspect=W/H);im=np.frombuffer(Fo.read(components=3),np.uint8).reshape(H,W,3)[::-1]
    if S0['hud']:
        im=im.copy();px_=lambda p:(lambda q:(int((q[0]/q[3]*.5+.5)*W),int((.5-q[1]/q[3]*.5)*H)))(proj(np.radians(S0['fov']),S0['near'],90000)@look(S0['eye'],S0['tgt'],S0['roll'])@np.r_[p,1]);S0['hud'](im,px_,t)
    if dbg:print(i,round(t,2),round(time.time()-t0,2),'s',flush=True)
    return im
JOB=json.load(open(os.environ.get('JOB','/tmp/v/cr20c/job.json')))
if __name__=='__main__':
    if sys.argv[1]=='s':   # s escena:segundo ...   -> hoja
        o=[]
        for a in sys.argv[2:]:i,t=a.split(':');im=frame(int(i),float(t),True,3)[:,:,::-1];cv2.imwrite(f's{i}_{t}.jpg',im,[1,92]);o.append(cv2.resize(im,(480,853),interpolation=3))
        cv2.imwrite('sheet.jpg',np.vstack([np.hstack(o[k:k+4]+[o[0]*0]*(4-len(o[k:k+4]))) for k in range(0,len(o),4)]) if len(o)>1 else o[0])
    else:                  # r trozo total -> clips sNN_fFFFFF.mp4
        a,n,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];os.makedirs(out,exist_ok=True);al=[(i,k) for i,s in enumerate(JOB['scenes']) for k in range(s['frames'])];m=len(al);al=al[a*m//n:(a+1)*m//n];pr=None;cur=None
        for i,k in al:
            if i!=cur:
                if pr:pr.stdin.close();assert pr.wait()==0
                cur=i;pr=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p {out}/s{i:02d}_f{k:05d}.mp4',shell=True,stdin=subprocess.PIPE)
            s=JOB['scenes'][i];pr.stdin.write(frame(s['shot'],s['t0']+k/FPS*s.get('k',1.)).tobytes())
        pr.stdin.close();assert pr.wait()==0

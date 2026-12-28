COM='''#version 430
#define PI 3.14159265
uniform mat4 VP;uniform vec3 eye;uniform vec3 sun;uniform float T;
const vec3 BR=vec3(5.8,13.5,33.1)*1e-6;const float BM=1.5e-5;const float HR=8000.,HM=1300.;
const vec3 SUNI=vec3(1.0,.96,.90)*17.;
float od(float h0,float dz,float t,float H){float a=exp(-max(h0,0.)/H);float k=dz/H;return abs(k*t)<1e-3?a*t:a*(1.-exp(-clamp(k*t,-30.,60.)))/k;}
vec3 sunT(float h){float m=1./(max(sun.z,.0)+.05);return exp(-(BR*HR*exp(-max(h,0.)/HR)+BM*1.1*HM*exp(-max(h,0.)/HM))*m);}
// dispersion Rayleigh+Mie integrada analiticamente por especie (aire + sol), con termino multiple aproximado
void air(vec3 o,vec3 d,float t,out vec3 ins,out vec3 tr){
 float dz=d.z; if(t>9e4) dz=max(dz,0.)*.98+.012;
 float r=od(o.z,dz,t,HR),m=od(o.z,dz,t,HM);vec3 e=BR*r+BM*1.1*m;tr=exp(-e);
 float mu=dot(d,sun);float pr=.0597*(1.+mu*mu);const float g=.76;float pm=.1194*(1.-g*g)*(1.+mu*mu)/((2.+g*g)*pow(1.+g*g-2.*g*mu,1.5));
 vec3 S=(BR*r*pr+BM*m*pm);vec3 st=sunT(o.z+dz*min(t,6000.)*.4);
 vec3 amb=vec3(.20,.33,.55)*.16;ins=(S*st+(BR*r+BM*m)*amb*.8)/max(e,1e-6)*(1.-tr)*SUNI;}
vec3 sky(vec3 o,vec3 d){vec3 i,t;air(o,d,1.2e5,i,t);return i;}
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
float D_(float nh,float a){float a2=a*a;float q=nh*nh*(a2-1.)+1.;return a2/(PI*q*q);}
float V_(float nv,float nl,float a){float k=a*.5;return .25/((nv*(1.-k)+k)*(nl*(1.-k)+k));}
'''
CL='''
uniform sampler3D N3;uniform float cScale;
const float CB=520.;
// cobertura (tiempo meteorologico) y perfil vertical de cumulos
vec2 weather(vec2 p){float a=textureLod(N3,vec3(p/9000.,.13),0).r;float b=textureLod(N3,vec3(p/2900.+.37,.61),0).r;
 float cov=a*.55+b*.45;float far=smoothstep(5000.,15000.,length(p-vec2(-1000,-800)));
 vec2 q=p-vec2(1900,1900);float city=exp(-dot(q,q)/(2200.*2200.));
 return vec2(clamp((cov-mix(.505,.44,far)-city*.12)*5.5,0.,1.),mix(430.,1500.,far*a)+300.*b);}
float dens(vec3 p,bool det){float ld=length(p-eye);float l0=clamp(log2(ld*.0016/5.9),0.,4.),l1=clamp(log2(ld*.0024/1.33),0.,5.);vec2 w=weather(p.xy);if(w.x<=0.)return 0.;float h=(p.z-CB)/w.y;if(h<0.||h>1.)return 0.;
 float prof=smoothstep(0.,.10,h)*(1.-smoothstep(.35,1.,h));
 vec4 n=textureLod(N3,p/vec3(760.,760.,620.)+vec3(T*.0015,0,0),l0);float base=n.g*.65+n.b*.35;
 float d=base-(1.-w.x*prof)*.86; if(d<=0.)return 0.;
 if(det){vec4 m=textureLod(N3,p/170.+n.rgb*.12,l1);d-=(1.-(m.g*.6+m.b*.4))*.20*(1.-d);}
 return clamp(d*3.2,0.,1.);}
'''
NOISE='''#version 430
layout(local_size_x=8,local_size_y=8,local_size_z=1)in;layout(rgba16f,binding=0)writeonly uniform image3D O;uniform int Nn;
vec3 h33(vec3 p,float m){p=mod(p,m);p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
float per(vec3 x,float m){vec3 i=floor(x),f=fract(x),u=f*f*f*(f*(f*6.-15.)+10.);float r=0.;for(int k=0;k<8;k++){vec3 o=vec3(k&1,(k>>1)&1,k>>2);vec3 g=h33(i+o,m)*2.-1.;vec3 w=mix(1.-u,u,o);r+=w.x*w.y*w.z*dot(g,f-o);}return r;}
float wor(vec3 x,float m){vec3 i=floor(x),f=fract(x);float d=1.;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){vec3 o=vec3(a,b,c);vec3 q=o+h33(i+o,m)-f;d=min(d,dot(q,q));}return 1.-sqrt(d);}
void main(){vec3 p=(vec3(gl_GlobalInvocationID)+.5)/float(Nn);float P=0.,a=.5;float m=4.;for(int i=0;i<5;i++){P+=a*per(p*m,m);a*=.55;m*=2.;}
 float w1=wor(p*4.,4.)*.625+wor(p*8.,8.)*.25+wor(p*16.,16.)*.125,w2=wor(p*8.,8.)*.625+wor(p*16.,16.)*.25+wor(p*32.,32.)*.125;
 float pw=clamp(P*.9+.5,0.,1.);imageStore(O,ivec3(gl_GlobalInvocationID),vec4(pw,clamp(mix(pw,w1*1.15,.62),0.,1.),w2,wor(p*16.,16.)));}'''
# espectro de olas Gerstner -> mosaico periodico (desplazamiento y pendientes)
GER='''#version 430
layout(local_size_x=16,local_size_y=16)in;layout(rgba16f,binding=0)writeonly uniform image2D O;uniform float T,SZ;uniform int M,NW;uniform vec4 W[64];
void main(){vec2 p=(vec2(gl_GlobalInvocationID)+.5)/float(M)*SZ;vec2 s=vec2(0);float h=0.,J=0.;
 for(int i=0;i<NW;i++){vec2 k=W[i].xy;float A=W[i].z,ph=dot(k,p)-W[i].w*T+float(i)*2.4;float K=length(k);
  // Gerstner: avance horizontal Q hacia la cresta
  ph+=.75*K*A*cos(ph);float c=cos(ph),sn=sin(ph);s+=k*A*c;h+=A*sn;J+=K*A*sn;}
 imageStore(O,ivec2(gl_GlobalInvocationID),vec4(s,h,J));}'''
GV=COM+'''in vec3 P;out vec3 w;uniform sampler2D GM,OC;uniform vec4 MR;void main(){w=P;vec2 u=(P.xy/1000.-MR.xy)/MR.z;float sd=textureLod(GM,clamp(u,0.,1.),0).g;
 if(sd<-20.)w.z+=textureLod(OC,P.xy/512.,3.).z*1.5;gl_Position=VP*vec4(w,1);}'''
GF=COM+CL+'''in vec3 w;layout(location=0)out vec4 o;uniform sampler2D GM,LU,OC;uniform vec4 MR;uniform vec4 WK[24];uniform vec4 WK2[24];uniform int NK;uniform float px;
float shc(vec3 p){float s=0.;for(int i=0;i<4;i++){float z=CB+60.+float(i)*95.;s+=dens(p+sun*(z-p.z)/sun.z,false);}return exp(-s*1.5);}
float n2(vec2 p){return textureLod(N3,vec3(p,.27),0.).r;}
void main(){vec3 V=eye-w;float t=length(V);V/=t;vec2 u=(w.xy/1000.-MR.xy)/MR.z;vec2 uc=clamp(u,.002,.998);vec2 G=texture(GM,uc).rg;vec4 L=texture(LU,uc);
 float foot=t*px/max(V.z,.05);float wob=(n2(w.xy/220.)-.5)*22.+(n2(w.xy/60.)-.5)*9.;float sd=G.g+wob;
 float cs=shc(w);vec3 S=sunT(w.z)*SUNI*cs;vec3 up=sky(vec3(0,0,100),normalize(vec3(.3,.2,.8)))*2.6;vec3 c;
 if(sd<0.&&u.y<1.02){ // OCEANO: Gerstner + Fresnel + GGX con varianza de pendiente segun la distancia
  float lod=log2(max(foot/.5,1.));vec4 a=textureLod(OC,w.xy/512.,lod),b=textureLod(OC,w.yx/173.+.3,max(lod+1.5,0.));
  float sh=smoothstep(-20.,-900.,sd);float cam=mix(.45,1.,sh);vec2 sl=(a.xy+b.xy*.55)*cam*1.0;
  float gust=n2(w.xy/2600.+.2);float var=.0028+.0105*clamp(lod/6.5,0.,1.)*cam;var*=mix(.55,1.5,gust);
  float wake=0.,wl=0.;for(int i=0;i<NK;i++){vec2 q=w.xy-WK[i].xy;vec2 e=WK[i].zw;float x=-dot(q,e),y=abs(e.x*q.y-e.y*q.x);float Lh=WK2[i].x,B=WK2[i].y;
    if(x>-Lh*.55&&x<Lh*7.){float xx=x+Lh*.5;float f=exp(-xx/(Lh*2.0))*smoothstep(7.,4.,x/Lh);float turb=smoothstep(B*(.55+xx/Lh*.16),0.,y)*step(Lh*.4,x)*f*1.2;float arm=exp(-pow((y-B*.4-xx*.17)/(B*.10+xx*.018),2.))*exp(-xx/(Lh*1.1))*.6;wake+=turb+arm*.75;}}
  vec3 N=normalize(vec3(-sl,1));float nv=max(dot(N,V),.02);float F=.02+.98*pow(1.-max(dot(vec3(0,0,1),V),0.),5.)*.75+.0;
  vec3 R=reflect(-V,N);R.z=abs(R.z)+.05;vec3 refl=sky(vec3(0,0,20),normalize(R));
  vec3 H=normalize(V+sun);float al=sqrt(var*2.);float nh=max(dot(N,H),0.),nl=max(dot(N,sun),.01);
  vec3 spec=S*D_(nh,al)*V_(nv,nl,al)*(.02+.98*pow(1.-max(dot(V,H),0.),5.))*nl;
  float sed=n2(w.xy/1900.+.6);vec3 deep=vec3(.006,.045,.075),mid=vec3(.012,.105,.115),shal=vec3(.09,.20,.155);
  vec3 wc=mix(shal,mid,smoothstep(-10.,-260.-300.*sed,sd));wc=mix(wc,deep,smoothstep(-350.,-2600.,sd+900.*(sed-.5)));
  wc=mix(wc,vec3(.028,.095,.075),.6*smoothstep(-2300.,-3300.,w.x)*smoothstep(-3600.,-2200.,w.y));
  c=wc*(S*.30*max(sun.z,0.)+up*.33)*(1.+1.6*(a.z)*.12)+F*refl+spec;
  float cap=smoothstep(.62,1.05,a.w+b.w*.5+(gust-.5)*.6)*sh*smoothstep(3.5,.5,lod);
  float surf=smoothstep(-26.,-4.,sd+6.*sin(T*.5+sd*.12+wob))*smoothstep(.45,.6,n2(w.xy/35.+T*.01));
  float r_=textureLod(N3,vec3(w.xy/17.,.4),0.).b;float fm=clamp(cap*.55+surf*.75+wake*smoothstep(.36,.66,n2(w.xy/31.)*.6+r_*.4)*.95,0.,.95);c=mix(c,vec3(.72,.76,.78)*(S*.31*sun.z*1.3+up*.4),fm);
  float via=smoothstep(.25,.6,L.b);if(via>0.){vec3 rc=mix(vec3(.34,.335,.32),vec3(.10,.10,.105),smoothstep(.62,.80,L.b));rc*=.9+.2*n2(w.xy/40.);c=mix(c,rc*(S*sun.z/PI*1.0+up*.33),via);}
 }else{
  vec2 e=vec2(1./4096.,0);vec3 N=normalize(vec3(textureLod(GM,uc-e.xy,0.).r-textureLod(GM,uc+e.xy,0.).r,textureLod(GM,uc-e.yx,0.).r-textureLod(GM,uc+e.yx,0.).r,2.*MR.z*1000./4096.));
  if(u.x<0.||u.x>1.||u.y>1.||u.y<0.){vec3 q=normalize(cross(dFdx(w),dFdy(w)));N=normalize(mix(vec3(0,0,1),q*sign(q.z),.8));}
  float r1=n2(w.xy/47.),r2=n2(w.xy/410.),r3=textureLod(N3,vec3(w.xy/36.,.7),0.).b,r4=textureLod(N3,vec3(w.xy/120.,.3),0.).g;
  float fin=exp(-foot*.18);
  vec3 tree=mix(vec3(.018,.040,.012),vec3(.055,.090,.024),r4*.6+r2*.5)*(.45+1.1*mix(.5,r3,fin));vec3 grass=mix(vec3(.10,.13,.045),vec3(.17,.16,.08),r2);
  float urb=u.y>1.?0.:L.r;float gm=smoothstep(.52,.66,r2+(r1-.5)*.4)*(1.-L.a*.35);vec3 jung=mix(tree,grass,gm*.55);
  vec3 asph=mix(vec3(.13,.125,.12),vec3(.24,.225,.20),r1);vec3 cty=mix(asph,tree*1.3,smoothstep(.50,.60,r4+(r1-.5)*.5));
  vec3 al=mix(jung,cty,smoothstep(.15,.5,urb));vec2 gq=w.xy-vec2(3050.,3750.);gq=vec2(gq.x*.8139+gq.y*.5810,-gq.x*.5810+gq.y*.8139);vec2 gs=abs(fract(gq/vec2(189.,105.)+.5)-.5)*vec2(189.,105.);float st=smoothstep(7.5,5.5,min(gs.x,gs.y));float big=smoothstep(13.,11.,abs(fract(gq.y/630.+.5)-.5)*630.);
  al=mix(al,vec3(.085,.085,.088),max(st*smoothstep(.12,.3,urb),big*smoothstep(.05,.2,urb))*.9);float bw=6.+22.*smoothstep(.42,.62,n2(w.xy/700.+.1));al=mix(al,vec3(.40,.35,.26),smoothstep(bw,bw*.4,sd)*(1.-urb*.5)*.85);al=mix(al,vec3(.05,.05,.052),smoothstep(.2,.55,L.b));
  N=normalize(N+vec3(r3-.5,r1-.5,0)*.9*L.a*fin);
  c=al*(S*max(dot(N,sun),0.)/PI*1.25+up*(.30+.12*N.z));}
 vec3 i,tr;air(eye,-V,t,i,tr);o=vec4(c*tr+i,1);}'''
# cajas instanciadas (edificios, barcos, puente)
BV=COM+'''in vec3 P,N;in vec4 A;in vec4 B;in float C;out vec3 w,n,q;flat out vec4 a;flat out vec2 sr;void main(){float c=cos(B.z),s=sin(B.z);vec3 p=vec3(P.xy*vec2(A.w,B.x),P.z*B.y);
 w=A.xyz+vec3(p.x*c-p.y*s,p.x*s+p.y*c,p.z);n=vec3(N.x*c-N.y*s,N.x*s+N.y*c,N.z);q=p;a=vec4(A.w,B.x,B.y,B.w);sr=vec2(C,0);gl_Position=VP*vec4(w,1);}'''
BF=COM+CL+'''in vec3 w,n,q;flat in vec4 a;flat in vec2 sr;layout(location=0)out vec4 o;uniform float px;
vec3 pal(float s){s*=9.;return s<1.?vec3(.45,.07,.05):s<2.?vec3(.05,.13,.33):s<3.?vec3(.08,.27,.18):s<4.?vec3(.55,.27,.05):s<5.?vec3(.5,.5,.5):s<6.?vec3(.32,.05,.05):s<7.?vec3(.04,.22,.36):s<8.?vec3(.6,.5,.12):vec3(.16,.17,.19);}
void main(){vec3 V=eye-w;float t=length(V);V/=t;float s=0.;for(int i=0;i<3;i++){float z=CB+80.+float(i)*120.;s+=dens(w+sun*(z-w.z)/sun.z,false);}
 vec3 S=sunT(w.z)*SUNI*exp(-s*1.8);vec3 up=sky(vec3(0,0,100),normalize(vec3(.3,.2,.8)))*2.6;float ty=a.w,r=sr.x;vec3 al=vec3(.4);float ro=.7,F0=.04,gl=0.;float foot=t*px;
 float ao=mix(.45,1.,smoothstep(0.,26.,q.z+(n.z>.5?18.:0.)));
 if(ty<1.5){ if(n.z>.5){float k=h11(r*71.3);al=k<.33?vec3(.38,.13,.08):k<.55?vec3(.40,.40,.41):k<.7?vec3(.30,.09,.06):k<.88?vec3(.55,.53,.49):vec3(.14,.23,.26);al*=.75+.5*h11(r*13.7);al*=.92+.08*sin(q.x*6.)*exp(-foot);}else{al=mix(vec3(.6,.55,.46),vec3(.5,.42,.34),h11(r*9.));} }
 else if(ty<2.5){al=n.z>.5?mix(vec3(.36,.15,.09),vec3(.48,.24,.14),h11(r*7.)):mix(vec3(.72,.66,.52),vec3(.66,.5,.36),h11(r*3.));}
 else if(ty<5.){float fl=3.6;vec2 g=vec2(abs(n.x*0.+dot(vec2(1),abs(q.xy)*step(abs(q.xy),a.xy-.05))),q.z);float f=exp(-foot*.55);
  if(n.z>.5){al=vec3(.36,.355,.34)*(.7+.5*h11(r*5.));float e=max(abs(q.x)-a.x,abs(q.y)-a.y);al=mix(al,vec3(.6),step(-1.2,e)*.5);}
  else{float band=smoothstep(.30,.38,fract(g.y/fl))*smoothstep(1.,.93,fract(g.y/fl));float col=step(.16,fract(g.x/3.4));float win=band*col;win=mix(.55,win,f);
   vec3 wall=mix(vec3(.74,.73,.70),vec3(.58,.53,.46),h11(r*17.));float gk=h11(r*29.);if(gk>.6){win=mix(.86,.8+.2*band,f);wall=vec3(.3,.34,.36);}if(ty>3.5){wall=vec3(.1,.36,.30);win=.8;}
   vec3 gc=mix(vec3(.02,.05,.06),vec3(.03,.09,.11),h11(r*41.));if(ty>3.5)gc=vec3(.01,.16,.12);al=mix(wall,gc,win);gl=win;}}
 else if(ty<10.5)al=n.z>.5?vec3(.20,.085,.06):mix(vec3(.03,.05,.09),vec3(.26,.04,.03),step(.55,r));
 else if(ty<11.5){al=pal(r)*(.8+.4*h11(r*77.));if(n.z<.5)al=pal(fract(r*7.+floor(q.z/2.6)*.37));al*=.85+.15*step(.08,fract(q.z/2.6));}
 else if(ty<12.5)al=vec3(.74);else if(ty<13.5)al=mix(vec3(.24,.09,.06),vec3(.12,.24,.17),r);else if(ty<14.5){al=n.z>.5?mix(vec3(.10),vec3(.6),step(abs(q.y),.25)):vec3(.42);}else al=vec3(.40,.43,.44);
 float nl=max(dot(n,sun),0.);vec3 c=al*(S*nl/PI*1.2+up*(.20+.16*n.z)*ao+S*sun.z*.035*(1.-n.z));
 if(gl>0.){vec3 R=reflect(-V,n);float F=.05+.95*pow(1.-max(dot(n,V),0.),5.);vec3 e=R.z>0.?sky(w,normalize(R+vec3(0,0,.02))):vec3(.05,.07,.07)*S.g*.12;c+=gl*(F+.12)*e;
  vec3 jn=normalize(n+vec3(h22(floor(q.xz/7.)+r*9.)-.5,0)*.02);vec3 H=normalize(V+sun);c+=gl*S*D_(max(dot(jn,H),0.),.06)*.25*(.05+pow(1.-max(dot(V,H),0.),5.))*nl;}
 vec3 i,tr;air(eye,-V,t,i,tr);o=vec4(c*tr+i,1);}'''
FS='''#version 430
out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,.9999999,1);}'''
SKF=COM+'''in vec2 uv;out vec4 o;uniform mat4 IV;void main(){vec4 a=IV*vec4(uv*2.-1.,1,1);vec3 d=normalize(a.xyz/a.w-eye);vec3 c=sky(eye,d);float m=dot(d,sun);c+=sunT(eye.z)*SUNI*(smoothstep(.99995,.99998,m)*60.);o=vec4(c,1);}'''
# nubes volumetricas: raymarching con luz solar (Beer-powder, HG doble) en dos capas: detras y delante del avion
CF=COM+CL+'''in vec2 uv;layout(location=0)out vec4 bk;layout(location=1)out vec4 fr;uniform mat4 IV;uniform float tj,seed;uniform vec4 WI[3];
float hg(float m,float g){return (1.-g*g)/(4.*PI*pow(1.+g*g-2.*g*m,1.5));}
float wisp(vec3 p){float d=0.;for(int i=0;i<3;i++){vec3 q=(p-WI[i].xyz)/vec3(1.,1.,.42);float r=length(q)/WI[i].w;if(r<1.){vec4 n=textureLod(N3,p/210.,0),m=textureLod(N3,p/62.,0);d=max(d,clamp((1.-r*r)*1.15+(n.g*.75+m.g*.35)-1.22,0.,1.)*.16);}}return d;}
void main(){vec4 a=IV*vec4(uv*2.-1.,1,1);vec3 d=normalize(a.xyz/a.w-eye);bk=fr=vec4(0);
 float ign=fract(52.9829189*fract(dot(gl_FragCoord.xy+5.588238*seed,vec2(.06711056,.00583715))));
 float mu=dot(d,sun);float ph=mix(hg(mu,.72),hg(mu,-.22),.42)+.018;vec3 S=sunT(900.)*SUNI,A0=sky(vec3(0,0,900),vec3(0,0,1))*3.2,A1=vec3(.10,.16,.17)*S.g*.10;
 // hilos de nube cercanos al avion
 {float s0=0.,s1=420.;const int K=40;float dt=(s1-s0)/float(K);float Tr=1.;vec3 L=vec3(0);bool f=true;for(int i=0;i<K;i++){float s=s0+(float(i)+ign)*dt;if(f&&s>tj){fr=vec4(L,1.-Tr);L=vec3(0);Tr=1.;f=false;}
   float n=wisp(eye+d*s);if(n>0.){float ex=n*.11*dt;float q=exp(-ex);L+=Tr*(1.-q)*(S*(ph*1.6+.045)*.95+A0*.32);Tr*=q;}}
  bk=vec4(L,1.-Tr);}
 float t0,t1;float zt=2350.;if(abs(d.z)<1e-4)d.z=1e-4;float ta=(CB-eye.z)/d.z,tb=(zt-eye.z)/d.z;t0=max(min(ta,tb),0.);t1=max(ta,tb);if(eye.z>CB&&eye.z<zt)t0=0.;if(t1<0.)return;t1=min(t1,38000.);if(t0>=t1)return;
 float Tr=1.;vec3 L=vec3(0);float wd=0.,ws=0.;float s=t0;float ds=clamp((t1-t0)/70.,9.,1e5);s+=ign*ds;
 for(int i=0;i<150;i++){if(s>t1||Tr<.015)break;float st=max(ds*.45,s*.008+7.);vec3 p=eye+d*s;float n=dens(p,true);
  if(n>0.){float ls=0.,l=28.;for(int j=0;j<5;j++){ls+=dens(p+sun*l,j<2&&s<5000.)*l*.8;l*=1.75;}
   float ex=n*.034;float tau=ls*.034;float be=exp(-tau)+.32*exp(-tau*.28)*.6+.07*exp(-tau*.08);float pw=1.-.55*exp(-ex*60.);float hh=clamp((p.z-CB)/500.,0.,1.);
   vec3 E=S*be*ph*pw*4.1+mix(A1,A0*.42,hh);float q=exp(-ex*st);L+=Tr*(1.-q)*E;wd+=Tr*(1.-q)*s;ws+=Tr*(1.-q);Tr*=q;s+=st;}else s+=st*(s<6000.?1.35:1.6);}
 float al=1.-Tr;if(ws>0.){vec3 i,tr;air(eye,d,wd/ws,i,tr);L=L*tr+i*al;}
 bk=vec4(bk.rgb+(1.-bk.a)*L,1.-(1.-bk.a)*(1.-al));if(tj>1e5)fr=vec4(0);}'''
# avion PBR
JV='''#version 430
in vec3 P,N;in float K,AO;flat out float kk;uniform mat4 VP,J;uniform mat4 SM;out vec3 w,n,q,on;out float k,ao;out vec3 sc;void main(){vec4 a=J*vec4(P,1);w=a.xyz;n=mat3(J)*N;on=N;q=P;k=K;kk=K;ao=AO;vec4 s=SM*vec4(P,1);sc=s.xyz*.5+.5;gl_Position=VP*a;}'''
JF=COM+'''in vec3 w,n,q,on;flat in float kk;in float k,ao;in vec3 sc;layout(location=0)out vec4 o;uniform sampler2D TT,TB,TS;uniform sampler3D N3;uniform sampler2DShadow SH;uniform mat4 J;uniform float AB,csh,IR,alarm;uniform int pass_;uniform vec3 fl;uniform float fli;
vec3 env(vec3 R,float ro){vec3 u=sky(w,normalize(vec3(R.xy,max(R.z,.03))));vec3 g=vec3(.035,.075,.085)*sunT(0.)*SUNI*.42+sky(w,normalize(vec3(R.xy,.03)))*.35*exp(R.z*3.);float z=mix(.03,.6,ro);vec3 c=mix(g,u,smoothstep(-z,z,R.z));return c;}
void main(){float k=kk;vec3 V=normalize(eye-w),N=normalize(n),ON=normalize(on);bool in_c=false;if(dot(N,V)<0.){N=-N;ON=-ON;in_c=true;}
 float s=9.72-q.x;vec3 al;float ro=.5,me=0.;vec3 em=vec3(0);float line=1.;
 vec2 ut=vec2((s+.02)*208./4096.,(q.y+6.6)/13.2);vec2 us=vec2(ut.x,(q.z+2.)/6.2);vec3 aw=abs(ON);bool sd=aw.y>aw.z*1.05;
 vec4 tx=sd?texture(TS,us):(ON.z>0.?texture(TT,ut):texture(TB,ut));
 if(sd&&ON.y<0.){float c=s>14.6?32.55:(s<3.1?4.7:7.2);if(s>14.6||s<4.6)tx.b=texture(TS,vec2((c-s+.02)*208./4096.,us.y)).b;}
 float glass=0.;
 if(k<.5||(k>4.5)){
  // camuflaje de combate de dos grises con bordes duros
  vec3 cp=q+vec3(3.1,0,5.);float c0=textureLod(N3,cp/vec3(21.,17.,19.),0).r*.75+textureLod(N3,cp/vec3(9.,8.,8.)+.4,0).r*.25;
  float m1=smoothstep(.470,.476,c0),m2=smoothstep(.535,.541,c0);vec3 lt=vec3(.330,.365,.395),dk=vec3(.052,.066,.085),md=vec3(.140,.172,.205);
  al=mix(lt,md,m1);al=mix(al,dk,m2);if(ON.z<-.35&&!sd)al=mix(vec3(.30,.33,.36),vec3(.115,.140,.165),m2);
  if(s<1.95&&abs(q.y)<.6)al=vec3(.115,.125,.135);
  float g=textureLod(N3,q/2.3,0).b;al*=.9+.22*g;al*=1.+(tx.a-.5)*.75;
  float mk=(tx.b-.5)*2.;al=mix(al,vec3(.035,.04,.048),clamp(-mk,0.,1.)*.88);al=mix(al,vec3(.42,.035,.03),clamp(mk,0.,1.)*.9);
  al=mix(al,al*.42+vec3(.012,.010,.008),tx.g*.62);line=tx.r;al*=mix(.38,1.,line);ro=mix(.40,.62,tx.g)+.10*(g-.5)-(tx.a-.5)*.15;
  // metal desnudo por desgaste en bordes de ataque y paneles
  float wr=smoothstep(.70,.80,textureLod(N3,q/.55,0).g+(1.-line)*.22)*.7;me=wr*.45;al=mix(al,vec3(.46,.46,.45),wr*.35);
  // titanio tostado alrededor de motores
  float hot=smoothstep(15.6,17.0,s)*step(abs(q.y),1.42)*step(q.z,.5);vec3 ti=mix(vec3(.30,.27,.24),vec3(.20,.17,.19),textureLod(N3,vec3(q.x*.9,q.yz*.25),0).g);al=mix(al,ti*(.6+.8*tx.a)*mix(.5,1.,line),hot);me=mix(me,.88,hot);ro=mix(ro,.38+.2*g,hot);
  // cabina
  float zl=mix(.56,.80,clamp((s-3.)/3.6,0.,1.));glass=step(3.12,s)*step(s,6.75)*step(zl,q.z)*step(abs(q.y),.56);
  float fr=max(smoothstep(.055,.045,abs(s-4.02)),smoothstep(.05,.035,q.z-zl));fr=max(fr,smoothstep(6.62,6.66,s));glass*=1.-fr;
 }
 if(pass_==0&&glass>.5)discard;if(pass_==1&&glass<=.5)discard;
 if(k>4.5&&s>5.6){al=vec3(.30)*exp(-(s-5.9)*.9);ro=.6;}
 else if(k>3.5&&k<4.5){al=vec3(.36,.38,.40);ro=.42;float b=fract(s*.7);if(b<.035)al=vec3(.45,.3,.04);if(b>.5&&b<.53)al=vec3(.2,.13,.05);}
 else if(k>2.5&&k<3.5){float r=length(vec2(abs(q.y)-.72,q.z+.145));float d=clamp((18.56-s)/1.4,0.,1.);al=vec3(.12,.1,.09);ro=.7;em=mix(vec3(1.,.30,.06)*3.,vec3(1.,.62,.32)*26.,d)*AB*(.6+.4*smoothstep(.45,.0,r));}
 else if(k>1.5&&k<2.5){float a=atan(q.z+.145,abs(q.y)-.72);float st=smoothstep(.0,.12,abs(sin(a*7.5)));al=mix(vec3(.23,.19,.17),vec3(.34,.30,.29),textureLod(N3,vec3(a,q.x*1.4,0),0).g)*mix(.3,1.,st);al=mix(al,vec3(.16,.13,.20),smoothstep(17.8,18.4,s)*.6);me=.95;ro=.36;em=vec3(1.,.25,.05)*AB*.5*smoothstep(18.1,18.6,s);}
 // relieve de lineas de panel -> normal
 if(k<.5&&glass<.5){vec2 e=vec2(1.3/4096.,0);vec2 uu=sd?us:ut;vec2 ey=vec2(0,1.3/(sd?1289.:2745.));float gx,gy;
  if(sd){gx=texture(TS,uu+e).r-texture(TS,uu-e).r;gy=texture(TS,uu+ey).r-texture(TS,uu-ey).r;}else if(ON.z>0.){gx=texture(TT,uu+e).r-texture(TT,uu-e).r;gy=texture(TT,uu+ey).r-texture(TT,uu-ey).r;}else{gx=texture(TB,uu+e).r-texture(TB,uu-e).r;gy=texture(TB,uu+ey).r-texture(TB,uu-ey).r;}
  vec3 tg=mat3(J)*(sd?vec3(-gx,0,gy):vec3(-gx,gy,0));vec3 un=(textureLod(N3,q/1.7,0).rgb-.5)*.018;N=normalize(N-tg*.30+un);}
 float sh=0.;for(int i=0;i<4;i++){vec2 f=vec2(i&1,i>>1)-.5;sh+=texture(SH,vec3(sc.xy+f*1.3/2048.,sc.z-.0016))*.25;}sh*=csh;
 vec3 S=sunT(w.z)*SUNI;float nl=max(dot(N,sun),0.),nv=max(dot(N,V),.03);vec3 H=normalize(V+sun);float nh=max(dot(N,H),0.),vh=max(dot(V,H),0.);
 float a_=ao*ao*.35+ao*.65;vec3 c;
 if(glass>.5){vec3 R=reflect(-V,N);float F=.045+.955*pow(1.-nv,5.);vec3 in_=vec3(.012,.013,.014)*(1.+4.*smoothstep(.62,.5,abs(fract(s*.55)-.5)*2.))+vec3(.05,.03,.008)*.6;
  c=in_*S*.10+(F+.05)*env(R,.02)*vec3(1.05,.95,.75)+S*sh*D_(nh,.035)*V_(nv,nl,.035)*(.05+pow(1.-vh,5.))*nl;}
 else{vec3 F0=mix(vec3(.04),al,me);float a=max(ro*ro,.03);vec3 F=F0+(1.-F0)*pow(1.-vh,5.);vec3 sp=D_(nh,a)*V_(nv,nl,a)*F;vec3 df=al*(1.-me)/PI;
  c=(df+sp)*S*nl*sh;vec3 up=sky(w,normalize(vec3(.2,.3,.8)))*2.5+.0;vec3 dn=vec3(.065,.095,.10)*S*.45;vec3 ir=mix(dn,up,N.z*.5+.5);c+=al*(1.-me)*ir*a_*.62;
  vec3 R=reflect(-V,N);vec3 Fe=F0+(max(vec3(1.-ro),F0)-F0)*pow(1.-nv,5.);c+=env(R,ro)*Fe*a_*mix(1.,.55,ro);
  vec3 ld=fl-w;float l2=dot(ld,ld);ld/=sqrt(l2);c+=al*vec3(1.,.55,.22)*fli*max(dot(N,ld),0.)/(l2+4.)*a_;}
 if(pass_==1){vec3 R=reflect(-V,N);float F=.04+.96*pow(1.-nv,5.);float sp_=D_(nh,.03)*V_(nv,nl,.03)*(.05+pow(1.-vh,5.))*nl;vec3 r_=env(R,.02)*F*.9+S*sp_*.6;o=vec4(r_,clamp(F*.8+.10,0.,1.));return;}
 if(in_c&&k<.5&&s>3.1&&s<6.9&&q.z>-.2&&abs(q.y)<.62){float g_=textureLod(N3,q*2.1,0.).b;vec3 a_c=vec3(.055,.06,.06)*(.6+.8*g_);c=a_c*(S*nl*.25+vec3(.5,.7,.9)*1.2)+vec3(1.4,.04,.02)*alarm*.12;}
 c+=em;if(IR>.5){float ht=smoothstep(14.8,18.4,s)*step(abs(q.y),1.45);c=vec3(.40+.14*N.z+.10*nv+(tx.a-.5)*.10-(1.-line)*.10+ht*1.1+dot(em,vec3(.12)));}if(any(isnan(c))||any(isinf(c)))c=vec3(.05);o=vec4(min(c,vec3(400.)),1);}'''
# postcombustion: volumen marchado con diamantes de Mach
PV='''#version 430
in vec3 P;uniform mat4 VP,J;out vec3 q;void main(){q=P*vec3(1,1,1);gl_Position=VP*J*vec4(P,1);}'''
PF='''#version 430
in vec3 q;out vec4 o;uniform vec3 le;uniform float AB,T;uniform float cy;uniform sampler3D N3;
void main(){vec3 d=normalize(q-le);vec3 c=vec3(0);float L=9.5*AB;
 // solo caras traseras: entrada por interseccion con la caja
 vec3 lo=vec3(-8.84-L,cy-.8,-.945),hi=vec3(-8.80,cy+.8,.655);vec3 a=(lo-le)/d,b=(hi-le)/d;vec3 mn=min(a,b),mx=max(a,b);float t0=max(max(mn.x,mn.y),max(mn.z,0.)),t1=min(mx.x,min(mx.y,mx.z));{vec3 A=(vec3(-20.8,cy-.8,-.945)-le)/d,B=(hi-le)/d,X=max(A,B);float tm=min(X.x,min(X.y,X.z));if(length(q-le)<tm-.02)discard;}if(t1<=t0)discard;
 const int K=36;float dt=(t1-t0)/float(K);float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))+T*7.3));
 for(int i=0;i<K;i++){vec3 p=le+d*(t0+(float(i)+j)*dt);float x=(-8.82-p.x);float u=x/L;float r=length(p.yz-vec2(cy,-.145));float n=textureLod(N3,vec3((p.x+T*95.)*.16,p.yz*.55),0).g;
  float R=.40*(1.-u*.45)+.05*sin(x*3.)*exp(-u*2.);R*=.86+.32*n;float e=smoothstep(R,R*.25,r)*pow(max(1.-u,0.),1.35);float core=smoothstep(R*.62,0.,r)*exp(-u*2.6);
  float mp=1.05;float ph=fract(x/mp)-.5;float dia=exp(-ph*ph*38.)*smoothstep(.30,.0,r+abs(ph)*.35)*exp(-u*3.2)*step(.35,x);
  c+=dt*(vec3(1.,.36,.10)*e*2.6+vec3(.42,.46,1.)*core*3.4+vec3(1.,.80,.55)*dia*22.);}
 o=vec4(c*AB*AB*1.25,0);}'''
# particulas GPU: el estado sale de una funcion cerrada en el vertex shader (nacimiento, arrastre, gravedad, turbulencia)
QV=COM+'''uniform sampler2D TR,TM;uniform float TN,TNm,Vj,kd,burn,sdt,big;uniform vec3 camR,camU,camV;uniform int mode;uniform float t0,rate,life;uniform vec4 FL[32];uniform int NF;uniform vec4 xp;out vec2 c;out vec4 col;out float add;
void Jt(sampler2D X,float n,float t,out vec3 p,out mat3 m){float u=(t+3.)*120.+.5;p=textureLod(X,vec2(u/n,.125),0.).xyz;m=mat3(textureLod(X,vec2(u/n,.375),0.).xyz,textureLod(X,vec2(u/n,.625),0.).xyz,textureLod(X,vec2(u/n,.875),0.).xyz);}
void main(){int id=gl_InstanceID;c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;col=vec4(0);add=0.;gl_Position=vec4(9,9,9,1);vec3 p;mat3 m;vec3 w;float sz;vec3 rel=vec3(0);vec3 r=vec3(h11(float(id)+.5),h11(float(id)*1.7+9.1),h11(float(id)*2.3+4.7))*2.-1.;
 if(mode==0){int side=id&1;float n=float(id>>1);float per=1./rate;float b=floor(T/per)*per-n*per;float ag=T-b;if(ag<0.||ag>life)return;Jt(TR,TN,b,p,m);vec3 l=vec3(-4.6,side==0?6.45:-6.45,.22);w=p+m*l;rel=m[0]*230.;w+=r*(.02+ag*.45)+m[2]*-ag*2.;sz=.10+ag*.75;col=vec4(vec3(1.),.20*t0*exp(-ag*3.2)*smoothstep(0.,.012,ag));}
 else if(mode==1){float ag=r.x*.5*life+.5*life;Jt(TR,TN,T,p,m);float y=mix(1.2,5.2,pow(abs(r.y),1.3))*sign(r.z);vec3 l=vec3(1.4-(abs(y)-1.75)*1.02-.6-1.2*fract(r.y*9.7),y,.55+.25*fract(r.z*17.));w=p+m*(l+vec3(-ag*30.,r.z*.1,2.*ag));sz=.42+ag*2.2;col=vec4(vec3(1.),.055*t0*smoothstep(5.4,3.,abs(y))*smoothstep(0.,.03,ag)*(1.-ag/life));}
 else if(mode==5){ // estela de humo del misil
  float n=float(id)+fract(h11(float(id)*.37));float ag=life*n/rate;float b=T-ag;b=floor(b*rate/life)/rate*life;b=(floor(T*rate/life)-float(id))*life/rate;ag=T-b;if(ag<0.||ag>life)return;Jt(TM,TNm,b,p,m);float s=mod(floor(T*rate/life)-float(id),4096.);vec3 q=vec3(h11(s+.5),h11(s*1.7+3.),h11(s*2.3+7.))*2.-1.;w=p-m[0]*1.6+q*(.03+ag*1.3)+vec3(0,0,ag*.4);sz=.09+1.5*pow(ag,.72);float L=exp(-ag*26.);col=vec4(vec3(1.02)+vec3(7.,3.2,1.)*L,.55*smoothstep(0.,.015,ag)*exp(-ag*1.1)*(1.-ag/life));}
 else if(mode==6){float ag=T-xp.w;if(ag<0.||ag>3.)return;float a=fract(h11(float(id)*.91))*6.283;float z=r.x;vec3 d=vec3(sqrt(1.-z*z)*cos(a),sqrt(1.-z*z)*sin(a),z);float lob=.35+1.25*h11(floor(a*1.6)+floor(z*2.5)*7.+3.);float sp=14.*pow(abs(r.y),.5)*lob;float hv=h11(float(id)*5.1+2.);w=xp.xyz+d*sp*(1.-exp(-3.4*ag))/3.4*1.6+camV*0.+vec3(0,0,ag*1.2);sz=.35+2.4*(1.-exp(-3.*ag))*(.45+.8*hv);float h=exp(-ag*(4.+7.*hv));if((id&3)==0){add=1.;rel=vec3(0);w=xp.xyz+d*sp*2.6*(1.-exp(-2.*ag))/2.;w.z-=2.5*ag*ag;sz=.10;col=vec4(vec3(1.,.55,.18)*60.*exp(-ag*2.4),1);}else col=vec4(mix(vec3(.16,.14,.13),vec3(15.,5.2,1.1),h)*(.55+.9*h11(float(id)*.77)),.42*smoothstep(0.,.03,ag)*exp(-ag*.8));}
 else{int f=id%NF;float tb=FL[f].x;float ag=T-tb;if(ag<0.)return;Jt(TR,TN,tb,p,m);vec3 v0=m*vec3(Vj+FL[f].w,FL[f].y,FL[f].z);vec3 st=p+m*vec3(-5.5,sign(FL[f].y)*1.2,-.9);
  #define FP(a) (st+v0*(1.-exp(-kd*(a)))/kd+vec3(0,0,-2.9*(a)*(a)))
  if(mode==4){if(ag>burn)return;w=FP(ag);rel=v0*exp(-kd*ag)-camV;sz=big*(.42+.10*sin(ag*61.+float(f)*2.))*smoothstep(0.,.10,ag);col=vec4(vec3(1.,.76,.45)*95.*(.8+.2*sin(ag*90.+float(f))),1);add=1.;}
  else{float q=(float(id/NF)+h11(float(id)*.731))/t0;float e=(mode==2?ag-q*.5:ag-q*life);if(e<0.||e>burn)return;float dt=ag-e;w=FP(e);vec3 vv=v0*exp(-kd*e);
   if(mode==2){w+=vv*(1.-exp(-2.5*dt))/2.5*.55+r*(2.+13.*dt)*dt*1.8+vec3(0,0,-6.*dt*dt);w+=r*.12;sz=big*(.045+.03*r.y);rel=vv*(1.+.55*exp(-2.5*dt))+r*8.-camV;col=vec4(mix(vec3(1.,.72,.35),vec3(1.,.22,.04),dt/.5)*34.*pow(1.-dt/.5,1.5),1);add=1.;}
   else{w+=vv*(1.-exp(-6.*dt))/6.*.9+r*(.10+1.3*dt);w.z+=1.0*dt;sz=.26+2.9*pow(dt,.75);float L=exp(-dt*7.);col=vec4(vec3(1.)+vec3(5.,2.2,.7)*L,.34*exp(-dt*1.1)*smoothstep(0.,.02,dt)*(1.-dt/life));}}}
 vec3 vd=normalize(w-eye);vec3 rp=rel-vd*dot(rel,vd);float rl=length(rp);if(rl>1.){vec3 a=rp/rl,b=cross(vd,a);w+=a*c.x*(sz+rl*sdt*.62)+b*c.y*sz;}else w+=(camR*c.x+camU*c.y)*sz;gl_Position=VP*vec4(w,1);}'''
QF=COM+'''in vec2 c;in vec4 col;in float add;out vec4 o;void main(){float r=dot(c,c);if(r>1.)discard;if(add>.5){float g=exp(-r*5.);o=vec4(col.rgb*g,0);}else{float a=col.a*(1.-r)*(1.-r);vec3 S=sunT(1100.)*SUNI;o=vec4(col.rgb*(S*.115+vec3(.18,.26,.36))*a,a);}}'''
COMP='''#version 430
in vec2 uv;out vec4 o;uniform sampler2D B,CB_,CF_,JT;void main(){float ws=0.;vec2 q=1./vec2(textureSize(CB_,0));vec4 cb=vec4(0),cf=vec4(0);for(int i=-2;i<3;i++)for(int k=-2;k<3;k++){float w=exp(-float(i*i+k*k)*.42);vec2 u=uv+vec2(i,k)*q*.8;cb+=texture(CB_,u)*w;cf+=vec4(texture(CF_,u))*w;ws+=w;}cb/=ws;cf/=ws;vec4 zz=vec4(0),j=texture(JT,uv);vec3 c=texture(B,uv).rgb;c=c*(1.-cb.a)+cb.rgb;c=c*(1.-clamp(j.a,0.,1.))+j.rgb;c=c*(1.-cf.a)+cf.rgb;o=vec4(c,1);}'''
DN='''#version 430
in vec2 uv;out vec4 o;uniform sampler2D A;uniform float th;void main(){vec2 p=1./vec2(textureSize(A,0));vec3 s=vec3(0);float ws=0.;for(int i=-1;i<3;i++)for(int j=-1;j<3;j++){vec3 c=texture(A,uv+(vec2(i,j)-.5)*p).rgb;float w=((i==0||i==1)?3.:1.)*((j==0||j==1)?3.:1.);if(th>0.){float l=max(c.r,max(c.g,c.b));c*=smoothstep(th,th*3.,l);w*=1./(1.+l*.02);c=min(c,vec3(120.));}s+=c*w;ws+=w;}o=vec4(s/ws,1);}'''
UP='''#version 430
in vec2 uv;out vec4 o;uniform sampler2D A,B;uniform float k;void main(){vec2 p=1./vec2(textureSize(A,0));vec3 s=vec3(0);for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)s+=texture(A,uv+vec2(i,j)*p).rgb*(i==0?2.:1.)*(j==0?2.:1.);o=vec4(s/16.*k+texture(B,uv).rgb,1);}'''
TM='''#version 430
in vec2 uv;out vec4 o;uniform sampler2D A,BL;uniform float ex,fr,aspect;
vec3 aces(vec3 v){v=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v;v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081);return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*v,0.,1.);}
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){vec2 d=uv-.5;float r2=dot(d*vec2(aspect,1),d*vec2(aspect,1));vec2 ca=d*r2*.0035;vec3 c=vec3(texture(A,uv+ca*.5).r,texture(A,uv).g,texture(A,uv-ca*.5).b);c=c+texture(BL,uv).rgb*.055;c*=ex*(1.-r2*.34);
 c=aces(c*1.0);c=pow(c,vec3(1./2.2));float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.12);c=mix(c,c*c*(3.-2.*c),.28);c+=(h(gl_FragCoord.xy+fr*17.3)-.5)*.018;o=vec4(c,1);}'''

IRB=COM+"""in vec2 uv;out vec4 o;uniform mat4 IV;uniform sampler3D N3;void main(){vec4 a=IV*vec4(uv*2.-1.,1,1);vec3 d=normalize(a.xyz/a.w-eye);float g=mix(.17,.06,smoothstep(-.15,.45,d.z));vec3 q=d/max(abs(d.z)+.25,.1);float n=textureLod(N3,vec3(q.xy*.35+T*.01,.3),0.).r*.6+textureLod(N3,vec3(q.xy*1.1+T*.02,.7),0.).g*.4;g+=smoothstep(.48,.75,n)*.10*(1.-abs(d.z)*.5);o=vec4(vec3(g),1);}"""
IRT="""#version 430
in vec2 uv;out vec4 o;uniform sampler2D A,BL;uniform float fr;float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){vec2 u=uv;vec2 px=1./vec2(textureSize(A,0));u.x+=px.x*1.2*(h(vec2(floor(uv.y*480.),fr))-.5);float v=dot(texture(A,u).rgb,vec3(.34))+dot(texture(BL,u).rgb,vec3(.34))*.050;v=1.-exp(-v*1.05);v+=(h(floor(gl_FragCoord.xy/2.)+fr*7.)-.5)*.045;
 vec3 c=mix(vec3(.015,.01,.06),vec3(.22,.04,.38),smoothstep(.02,.22,v));c=mix(c,vec3(.80,.16,.26),smoothstep(.20,.46,v));c=mix(c,vec3(1.,.56,.10),smoothstep(.44,.68,v));c=mix(c,vec3(1.,.97,.80),smoothstep(.66,.92,v));
 c*=.93+.07*sin(uv.y*1920.*1.57);vec2 d=uv-.5;c*=1.-dot(d,d)*.9;o=vec4(c,1);}"""

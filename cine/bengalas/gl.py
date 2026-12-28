import sh
COM=sh.COM
# --- agua macro: nivel + frente del tsunami (bore: escalon turbulento, no ola de surf)
MAC='''uniform sampler3D N3;uniform float lvl,bH,bX,bW,bV,bD,bT,bR,bY,amp;
float nz(vec2 p){return textureLod(N3,vec3(p,.27),0.).r;}
float xf(float y,float dt){return bX-bV*dt+(nz(vec2(y/310.,.3))-.5)*bT*30.*min(bH*.25,2.)+(nz(vec2(y/70.,T*.03+.1))-.5)*bT*3.*min(bH,8.)-(y-bY)*(y-bY)*bR;}
float mac(vec2 p,out float s){s=xf(p.y,0.)-p.x;float f=smoothstep(0.,1.,s/bW);float z=lvl+bH*f*mix(1.,exp(-max(s-bW,0.)/bD),step(1.,bD));
 if(bT>0.){float e=exp(-pow((s-bW*.75)/(bW*1.1),2.));float n=textureLod(N3,vec3(p.x/22.-T*.10,p.y/22.,T*.05),0.).g*.6+textureLod(N3,vec3(p.x/7.-T*.3,p.y/7.,T*.13),0.).b*.4;z+=bH*bT*(n-.45)*.55*e*f+bH*bT*(n-.5)*.10*f;}return z;}
'''
SHD='''uniform sampler2DShadow SH;uniform mat4 SM;float shad(vec3 w,float b){vec4 s=SM*vec4(w,1);vec3 q=s.xyz*.5+.5;if(q.x<0.||q.x>1.||q.y<0.||q.y>1.||q.z>1.)return 1.;float r=0.;for(int i=0;i<4;i++)r+=texture(SH,vec3(q.xy+(vec2(i&1,i>>1)-.5)*1.4/2048.,q.z-b))*.25;return r;}
uniform float clS;uniform vec3 haze;vec3 fin(vec3 c,vec3 w){vec3 d=w-eye;float t=length(d);vec3 i,tr;air(eye,d/t,t,i,tr);return c*tr+i;}
vec3 amb(vec3 n){vec3 u=sky(vec3(0,0,60),normalize(vec3(sun.xy*.3+.2,.8)))*2.6;return mix(vec3(.10,.115,.10)*sunT(0.)*SUNI*max(sun.z,.15)*.45,u,n.z*.5+.5);}
'''
OV=COM+MAC+'''in vec2 P;out vec3 w;out float fs;uniform sampler2D OC,OC2,GM;uniform vec4 MR;uniform vec2 C0;uniform float ha,h0,land,r0;
void main(){float a=h0+P.x*ha;float r=P.y<=0.?0.:r0*pow(60000./r0,P.y);vec2 p=C0+vec2(cos(a),sin(a))*r;float s;float z=mac(p,s);vec2 u=(p-MR.xy)/MR.z;float g=land>.5&&u.x>0.&&u.y>0.&&u.x<1.&&u.y<1.?textureLod(GM,u,0.).r:(u.x>=1.?200.:-60.);if(land<.5)g=-4000.;
 float k=amp*clamp((z-g)/6.,0.,1.);float l=max(log2(r*.012/.5),0.),l2=max(log2(r*.012/.0625),0.);z+=k*textureLod(OC,p/512.,l).z+k*textureLod(OC2,p/64.,l2).z;w=vec3(p,z);fs=s;gl_Position=VP*vec4(w,1);}'''
OF=COM+MAC+SHD+'''in vec3 w;in float fs;layout(location=0)out vec4 o;uniform sampler2D OC,OC2,GM;uniform vec4 MR;uniform float px,gl,mud,land,wet;uniform vec3 deep;
void main(){vec3 V=eye-w;float t=length(V);V/=t;vec2 u=(w.xy-MR.xy)/MR.z;float g=-4000.;if(land>.5)g=textureLod(GM,clamp(u,.001,.999),0.).r;if(land>.5&&u.x>=1.)discard;float dp=w.z-g;if(dp<-.6)discard;
 float ft=t*px/max(abs(V.z),.06);float l=log2(max(ft/.5,1.)),l2=log2(max(ft/.0625,1.));float k=amp*clamp(dp/6.,.12,1.);vec4 a=textureLod(OC,w.xy/512.,l),b=textureLod(OC2,w.xy/64.,l2),c2=textureLod(OC2,w.yx/23.+.3,l2+1.5);vec2 sl=(a.xy+b.xy+c2.xy*.45)*k;
 float s,s1,e=max(.35,ft*.7);float m0=mac(w.xy,s);vec2 ms=vec2(mac(w.xy+vec2(e,0),s1)-m0,mac(w.xy+vec2(0,e),s1)-m0)/e;s=fs;
 float zone=smoothstep(-2.,bW,s);float front=exp(-pow((s-bW*.7)/(bW*1.0),2.))*smoothstep(-bW*.22,bW*.12,s);float var=.0016+.012*clamp(max(l,l2*.4)/7.,0.,1.)*amp;
 vec3 N=normalize(vec3(-sl-ms,1.));if(dot(N,V)<.02)N=normalize(N+V*(.03-dot(N,V)));float nv=max(dot(N,V),.02);float F=.02+.98*pow(1.-nv,5.);F*=mix(1.,.72,clamp(l/6.,0.,1.));
 float sh=shad(w,.002)*clS;vec3 S=sunT(w.z)*SUNI*sh;vec3 R=reflect(-V,N);R.z=abs(R.z)+.015;vec3 rf=sky(vec3(0,0,30),normalize(R));vec3 up=sky(vec3(0,0,60),normalize(vec3(.3,.2,.8)))*2.6;
 vec3 H=normalize(V+sun);float al=sqrt(var*2.);vec3 sp=S*D_(max(dot(N,H),0.),al)*V_(nv,max(dot(N,sun),.01),al)*(.02+.98*pow(1.-max(dot(V,H),0.),5.))*max(dot(N,sun),0.);
 vec3 mid=vec3(.010,.115,.125),sha=vec3(.12,.27,.22);vec3 wc=mix(mix(sha,mid,smoothstep(.5,14.,dp)),deep,smoothstep(8.,55.,dp));vec3 sand=vec3(.34,.27,.18);wc=mix(wc,sand,exp(-max(dp,0.)*1.1)*.75);
 float mm=mud*zone;wc=mix(wc,vec3(.115,.105,.065),mm*.85);
 // luz que atraviesa la cresta a contraluz
 float bk=pow(max(dot(-V,normalize(vec3(sun.xy,.05))),0.),3.);float thin=clamp((w.z-lvl)/max(bH,1.),0.,1.);vec3 sss=vec3(.05,.42,.33)*bk*(thin*front*1.5+.10*clamp(a.z*amp,0.,1.5))*sunT(3.)*SUNI*.22*(1.-mm*.4);
 sp=min(sp,vec3(9.));vec3 c=wc*(S*max(sun.z,.12)*.33+up*.34)+sss*(1.-F)+F*rf+sp;
 // espuma: cresta, frente y orilla
 vec2 q=w.xy-vec2(bV*T*.55*zone,0.);float n1=textureLod(N3,vec3(q/19.,T*.04),0.).g,n2=textureLod(N3,vec3(q/5.3,T*.09),0.).b,n3=textureLod(N3,vec3(q/1.35,T*.15),0.).b;float n=n1*.45+n2*.33+n3*.22*exp(-ft*2.);n+=.10*(1.-exp(-ft*2.));
 float fo=0.;if(bT>0.){float hi=clamp((w.z-lvl)/max(bH,.5),0.,1.1);float st=textureLod(N3,vec3(w.y/9.,(w.z-lvl)/26.-T*.25,.4),0.).g*.6+n2*.4;fo=front*smoothstep(.50,.68,mix(n,st,.5*smoothstep(.08,.3,hi)*smoothstep(1.02,.85,hi))+.30*smoothstep(.62,1.,hi)+.22*smoothstep(.22,.0,hi)-.02)*1.1;fo=max(fo,zone*exp(-max(s-bW,0.)/(26.+bH*9.))*smoothstep(.50,.66,n+.05));fo=max(fo,zone*.55*smoothstep(.60,.72,n));fo*=clamp(bT*1.4,0.,1.);}
 fo=max(fo,smoothstep(.95,1.5,(a.w+b.w)*amp)*smoothstep(.42,.6,n2)*.55*smoothstep(5.,1.,l));
 if(land>.5){float sw=dp+.22*sin(T*1.1+n1*9.+w.y*.03);fo=max(fo,smoothstep(.55,.08,sw)*smoothstep(.42,.62,n+.04)*.9*wet);fo=max(fo,smoothstep(.16,.03,dp)*.55*wet);}
 fo=clamp(fo,0.,1.);vec3 fN=normalize(N+vec3(n2-.5,n3-.5,0.)*1.1);vec3 fc=mix(vec3(.80,.84,.85),vec3(.60,.56,.47),mm*.6)*(S*(max(dot(fN,sun),0.)*.75+.25)/PI*1.15+up*(.30+.22*n2));c=mix(c,fc,fo);
 if(gl>0.){float x=s;c+=gl*vec3(.10,.95,1.15)*(2.6*exp(-x*x/(2.*bW*.02*bW*.02+ft*ft*2.))+.50*exp(-abs(x)/(bW*.16)))*(.75+.5*n1);}
 o=vec4(fin(c,w),1.);}'''
TV=COM+'''in vec3 P;out vec3 w;void main(){w=P;gl_Position=VP*vec4(P,1);}'''
TF=COM+MAC+SHD+'''in vec3 w;layout(location=0)out vec4 o;uniform sampler2D GM;uniform vec4 MR;uniform float px,wetz;
float gh(vec2 p){return texture(GM,clamp((p-MR.xy)/MR.z,.0005,.9995)).r;}
void main(){vec3 V=eye-w;float t=length(V);V/=t;float ft=t*px/max(V.z,.05);vec2 u=(w.xy-MR.xy)/MR.z;vec3 N;if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){float e=1.2;N=normalize(vec3(gh(w.xy-vec2(e,0))-gh(w.xy+vec2(e,0)),gh(w.xy-vec2(0,e))-gh(w.xy+vec2(0,e)),2.*e));}else{N=normalize(cross(dFdx(w),dFdy(w)));N*=sign(N.z);}
 float n1=nz(w.xy/47.),n2=nz(w.xy/310.),n3=textureLod(N3,vec3(w.xy/9.,.7),0.).b,n4=textureLod(N3,vec3(w.xy/2.1,.4),0.).b,fi=exp(-ft*3.),ff=exp(-ft*.35);float z=w.z+(n1-.5)*1.4;
 float n6=textureLod(N3,vec3(w.xy/.33,.2),0.).b;vec3 sand=vec3(.50,.40,.265)*(.80+.30*n3*ff+(.30*(n4-.5)+.45*(n6-.45))*exp(-ft*12.));float n5=textureLod(N3,vec3(w.xy/.55,.1),0.).b;vec3 grass=mix(vec3(.085,.135,.035),vec3(.20,.19,.075),n1*.7+n2*.3)*(.62+.7*n3*ff+(.8*(n4-.4)+.9*(n5-.45))*exp(-ft*8.));vec3 rockc=vec3(.20,.185,.16)*(.6+.8*n3);
 vec3 al=mix(sand,grass,smoothstep(3.1,4.3,z));al=mix(al,mix(vec3(.03,.06,.016),vec3(.06,.10,.028),n3)*(.7+.6*n1),smoothstep(17.,34.,w.z+n1*14.)*.9);al=mix(al,rockc,smoothstep(.80,.66,N.z)*smoothstep(5.,9.,w.z));
 // calles
 if(w.x>40.&&w.x<370.&&abs(w.y)<900.){float a=abs(w.x-58.);float r=smoothstep(4.4,4.1,a);float sx=abs(mod(w.x-58.+24.,48.)-24.),sy=abs(mod(w.y+36.,72.)-36.);float s=smoothstep(3.2,2.9,min(sx,sy));float rd=max(r,s*step(58.,w.x)*step(w.x,350.));vec3 as=vec3(.075,.075,.078)*(.85+.3*n4);
  as=mix(as,vec3(.55,.5,.3),smoothstep(.12,.07,a)*step(.45,fract(w.y/7.)));al=mix(al,as,rd);float ac=smoothstep(6.4,6.2,a)*(1.-r);al=mix(al,vec3(.42,.41,.38),ac);}
 float ro=.9,wetk=0.;float zz=w.z;wetk=smoothstep(wetz+.25,wetz-.35,zz+(n1-.5)*.5);
 // fondo que queda al descubierto: arena mojada, rizos, algas, piedras
 float rip=sin(w.x*2.2+n1*22.+sin(w.y*.25)*1.6);if(zz<1.2){N=normalize(N+vec3(rip*.13,0.,0.)*exp(-ft*2.5));al=mix(al,vec3(.035,.055,.02),smoothstep(.60,.72,n1*.55+n3*.45)*smoothstep(-.2,-2.,zz)*.8);}
 al*=mix(1.,.46,wetk);ro=mix(.9,.17,wetk*smoothstep(.62,.35,n3*.5+n1*.5));
 float sh=shad(w,.0012)*clS;vec3 S=sunT(w.z)*SUNI*sh;float nl=max(dot(N,sun),0.);vec3 c=al*(S*nl/PI*1.15+amb(N)*.36);
 if(wetk>0.){vec3 M=normalize(mix(N,vec3(0,0,1),.7));vec3 R=reflect(-V,M);R.z=abs(R.z)+.02;float F=.02+.98*pow(1.-max(dot(M,V),0.),5.);float pd=wetk*smoothstep(.58,.40,n1*.5+n3*.5);c+=F*sky(vec3(0,0,30),normalize(R))*mix(.25,1.,pd)*wetk;vec3 H=normalize(V+sun);float aa=mix(.32,.05,pd);c+=S*D_(max(dot(M,H),0.),aa)*.25*.04*nl*wetk;}
 o=vec4(fin(c,w),1.);}'''
MV=COM+'''in vec3 P,N,C;in float K;in vec4 I0,I1,I2;out vec3 w,n,q,cl,qn;flat out float k,sd;
mat3 rot(vec3 e){float a=cos(e.x),b=sin(e.x),c=cos(e.y),d=sin(e.y),f=cos(e.z),g=sin(e.z);return mat3(c*f,c*g,-d, b*d*f-a*g,b*d*g+a*f,b*c, a*d*f+b*g,a*d*g-b*f,a*c);}
void main(){mat3 R=rot(I1.xyz);w=I0.xyz+R*(P*I0.w);n=R*N;q=P;qn=N;cl=C;k=K;sd=I1.w;if(K>4.5&&K<6.5)cl*=I2.rgb;if(K<.5||(K>.5&&K<1.5)||K>8.5&&K<9.5||K>9.5&&K<10.5)cl*=mix(vec3(1),I2.rgb,I2.a*step(.99,min(C.r,min(C.g,C.b))));
 if(K>9.5&&K<10.5){w.xy+=vec2(sin(T*1.6+I0.x),cos(T*1.3+I0.y))*.012*P.z*max(P.z-3.,0.)*.5;}gl_Position=VP*vec4(w,1);}'''
MF=COM+MAC+SHD+'''in vec3 w,n,q,cl,qn;flat in float k,sd;layout(location=0)out vec4 o;uniform sampler2D TXT;uniform float px;uniform float wl,IR,alarm;
void main(){vec3 V=eye-w;float t=length(V);V/=t;vec3 N=normalize(n),Q=normalize(qn);float ft=t*px;if(dot(N,V)<0.){N=-N;Q=-Q;}vec3 al=cl;float ro=.75,F0=.04,em=0.;vec3 tr=vec3(0);float g=textureLod(N3,q*.21,0.).b,g2=textureLod(N3,q*.9,0.).b;bool B=false;
 if(k<.5){al*=.86+.28*g;}
 else if(k<1.5){ro=.28;al*=.95+.08*g;float ln=min(abs(fract(q.y*.55)-.5),abs(fract(q.x*.7)-.5));al*=mix(1.,.86,smoothstep(.012,.004,ln)*exp(-ft*30.));}
 else if(k<2.5){ro=.22;float x=q.x;float wv=smoothstep(-.95,-.75,q.z);al=mix(vec3(.50,.52,.54),al,wv);float st=q.z+.55-.10*(x+16.)*smoothstep(-4.,-20.,x);al=mix(al,vec3(.02,.30,.36),smoothstep(.02,-.02,abs(st+.12)-.16)*step(x,13.)+smoothstep(.02,-.02,-(q.z-.9+(x+10.)*.42))*step(x,-6.));
  float wd=step(-13.6,x)*step(x,12.2)*smoothstep(.17,.15,abs(fract(x/.56)-.5)*.56)*smoothstep(.23,.20,abs(q.z-.52));float dr=smoothstep(.05,.03,abs(abs(x-10.9)-.45))*step(abs(q.z-.1),1.);al=mix(al,vec3(.4),dr*.5*exp(-ft*20.));
  float ck=smoothstep(14.05,14.1,x)*smoothstep(15.75,15.7,x)*smoothstep(.42,.45,q.z+(x-14.)*.10)*smoothstep(1.16,1.12,q.z+(x-14.)*.18);float bar=smoothstep(.03,.05,abs(fract(atan(q.y,1.6)*3.2+.5)-.5)*.6);ck*=bar;wd=max(wd,ck);al=mix(al,vec3(.015,.02,.025),wd);ro=mix(ro,.05,wd);al*=1.-.12*smoothstep(.02,.008,abs(fract(x/3.1)-.5)*3.1)*exp(-ft*25.);}
 else if(k<3.5){ // casco: obra viva roja, marcas de calado, soldaduras y oxido
  float z=q.z;al=mix(vec3(.42,.040,.030),al,smoothstep(9.96,10.04,z));al=mix(al,vec3(.7),smoothstep(.16,.12,abs(z-10.25)));float pl=min(abs(fract(z/2.4)-.5)*2.4,abs(fract(q.x/9.+step(.5,fract(z/4.8))*.5)-.5)*9.);al*=1.-.25*smoothstep(.05,.015,pl)*exp(-ft*9.);
  float rs=smoothstep(.52,.75,textureLod(N3,vec3(q.x*.16,q.y*.02,z*.022),0.).g*.7+g*.42);al=mix(al,vec3(.20,.075,.028)*(.6+g2),rs*.62);al*=(.82+.34*g)*.55;float gr=smoothstep(10.4,9.2,z);al=mix(al,vec3(.05,.07,.035)*(.5+g2),gr*smoothstep(.5,.66,g*.6+g2*.4)*.75);
  vec2 u=vec2((q.x-69.2)/1.6*sign(-q.y),(z-6.)/8.);if(q.y>0.)u.x+=1.;if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){float m=texture(TXT,u).r;al=mix(al,vec3(.80,.80,.76)*(.7+.4*g),m*(1.-rs*.35));}ro=mix(.42,.8,rs);ro=mix(ro,.12,smoothstep(wl+.55,wl+.1,w.z+(g-.5)*.5));al*=mix(1.,.6,smoothstep(wl+.55,wl+.1,w.z+(g-.5)*.5));}
 else if(k<4.5){float c=abs(Q.x)>.5?q.y:q.x;float r=sin(c*22.);if(Q.z<.5){al*=1.+.22*r*exp(-ft*14.);}al*=.75+.4*g;al=mix(al,vec3(.16,.07,.03),smoothstep(.62,.78,g)*.5);}
 else if(k<5.5){vec2 f=abs(Q.x)>.5?vec2(q.y,q.z):vec2(q.x,q.z);al*=.82+.26*g;if(abs(Q.z)<.5){float fl=mod(f.y,2.9);vec2 c=vec2(abs(fract(f.x/3.+.5)-.5)*3.,abs(fl-1.65));float fr=smoothstep(.68,.66,c.x)*smoothstep(.78,.76,c.y);float in_=smoothstep(.56,.54,c.x)*smoothstep(.66,.64,c.y);al=mix(al,vec3(.72),fr);if(in_>.5){al=vec3(.03,.045,.05);ro=.06;B=true;}if(f.y<2.3&&abs(f.x-1.5)<.5&&abs(Q.y)>.5){al=vec3(.16,.09,.05);ro=.6;B=false;}}}
 else if(k<6.5){vec2 f=abs(Q.x)>.5?vec2(q.y,q.z):vec2(q.x,q.z);al*=.85+.2*g;if(abs(Q.z)<.5){vec2 c=vec2(abs(fract(f.x/2.6+.5)-.5)*2.6,abs(mod(f.y,3.)-1.55));if(c.x<.95&&c.y<.85){al=vec3(.035,.055,.065);ro=.05;B=true;if(h12(floor(vec2(f.x/2.6+.5,f.y/3.))+sd)>.72){al=vec3(.5,.45,.38);ro=.7;B=false;}}}}
 else if(k<7.5){al=vec3(.02,.028,.032);ro=.06;B=true;}
 else if(k<8.5){al=vec3(.35,.38,.36);ro=.05;B=true;em=2.2;}
 else if(k<9.5){float r=abs(fract(length(q.yz-vec2(0,9.))*3.1)-.5);al*=.7+.55*r+.3*(h12(floor(vec2(q.x*3.2,length(q.yz-vec2(0,9.))*3.1)))-.5);}
 else if(k<10.5){al*=.65+.7*g2;tr=al*vec3(1.4,1.5,.5);}
 else{al*=.55+.9*g;float we=smoothstep(wl+1.6,wl+.2,w.z+g);al*=mix(1.,.45,we);ro=mix(.85,.25,we);}
 if(k>11.5&&k<12.5){em=60.*step(.5,1.);al=vec3(.1);}else if(k>12.5&&k<13.5){al=vec3(.035,.02,.008);ro=.06;B=true;F0=.22;}else if(k>10.5&&k<11.5){}
 vec3 mn=vec3(textureLod(N3,q*1.7,0.).b-.5,g2-.5,g-.5);N=normalize(N+mn*(k>1.5&&k<2.5||B?.004:.05));
 float sh=shad(w+N*.05,.0010)*clS;vec3 S=sunT(w.z)*SUNI;float nl=max(dot(N,sun),0.),nv=max(dot(N,V),.03);vec3 H=normalize(V+sun);float a=max(ro*ro,.02);float Fs=F0+(1.-F0)*pow(1.-max(dot(V,H),0.),5.);
 vec3 c=S*nl*sh*(al/PI*1.15+D_(max(dot(N,H),0.),a)*V_(nv,nl,a)*Fs)+al*amb(N)*.40+tr*S*sh*max(-dot(N,sun),0.)*.16;vec3 R=reflect(-V,N);vec3 e=mix(vec3(.03,.08,.09)*S*.18,sky(vec3(0,0,40),normalize(vec3(R.xy,max(R.z,.02)))),smoothstep(-.12,.10,R.z));float Fe=F0+(max(1.-ro,F0)-F0)*pow(1.-nv,5.);c+=e*Fe*(B?1.8:1.);c+=em*vec3(1.,.82,.45);
 if(alarm>0.)c+=al*vec3(1.6,.05,.02)*alarm*max(dot(N,normalize(vec3(.3,.1,-.5))),0.)*3.;if(IR>.5)c=vec3(.30+.12*N.z+3.*step(11.5,k)*step(k,12.5));o=vec4(IR>.5?c:fin(c,w),1.);}'''
# salpicaduras del frente (estado en forma cerrada en el vertex shader)
QV=COM+MAC+'''uniform vec3 camR,camU;uniform vec2 yr;uniform vec4 hit;out vec2 c;out float a;out float z0;uniform int mode;
void main(){int id=gl_InstanceID;float f=float(id);c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;a=0.;gl_Position=vec4(9,9,9,1);vec4 r=vec4(h11(f+.5),h11(f*1.71+9.1),h11(f*2.33+4.7),h11(f*3.17+2.2));vec3 w;float sz,ag;
 if(mode==0){float L=.9+r.x*1.1;float ph=fract(T/L+r.y);ag=ph*L;float ep=floor(T/L+r.y);float y=mix(yr.x,yr.y,h11(f*.37+ep*7.3));float s;float x=xf(y,ag);float cl=nz(vec2(y/16.,ep*.17));if(cl<.46)return;float k=sqrt(clamp(bH,.5,14.));
  vec3 p=vec3(x-bW*(.25+.6*r.z),y,lvl+bH*(.45+.55*r.z));vec3 v=vec3(bV*(.95+.35*r.w)+k*.6,(r.x-.5)*k*1.4,k*(.5+2.0*r.w*r.z));w=p+v*ag+vec3(0,0,-4.9*ag*ag);if(w.z<lvl-.5)return;sz=(.025+.09*r.w*r.w)*k*(1.+ag*1.2);a=.40*(1.-ph)*smoothstep(0.,.08,ph);if(r.w>.9){sz*=5.;a*=.10;}}
 else{ag=T-hit.w-r.x*.9;if(ag<0.||ag>2.6)return;float an=r.y*6.283;float k=hit.z;vec3 v=vec3(cos(an)*k*.35-k*.12,sin(an)*k*.55,k*(.5+.8*r.z));w=vec3(hit.xy,lvl+bH*.6)+vec3(-5.+cos(an)*3.,sin(an)*5.,0.)+v*ag+vec3(0,0,-4.9*ag*ag);sz=(.07+.34*r.w*r.w)*(1.+ag*1.3);a=.26*(1.-ag/2.6)*smoothstep(0.,.1,ag);}
 w+=(camR*c.x+camU*c.y)*sz;z0=w.z;gl_Position=VP*vec4(w,1);}'''
QF=COM+'''in vec2 c;in float a,z0;out vec4 o;uniform float br;void main(){float r=dot(c,c);if(r>1.)discard;float k=a*(1.-r);o=vec4((sunT(2.)*SUNI*.20+vec3(.20,.27,.34))*br*k,k);}'''
# corte del oceano
CUT=COM+'''in vec2 uv;out vec4 o;uniform mat4 IV;uniform sampler3D N3;uniform float fx;uniform float iso[16];uniform int ni;
float nz(vec3 p){return textureLod(N3,p,0.).r;}
float bed(vec2 p){float x=p.x;float b=-3.9+smoothstep(-1.0,3.4,x)*3.45;b+=.55*exp(-pow((x+3.0)/.55,2.));b-=.35*exp(-pow((x+1.5)/.5,2.));b+=(nz(vec3(p*.21,.3))-.5)*1.3*smoothstep(3.6,.5,x)+(textureLod(N3,vec3(p*.9,.6),0.).g-.5)*.28*smoothstep(4.2,1.5,x);return min(b,-.10+smoothstep(4.2,5.4,x)*.36);}
float col(vec3 p){float d=p.x-fx-(nz(vec3(p.yz*.3,T*.1))-.5)*.25;float b=abs(bed(p.xy))+.05;float wd=.10+.055*b;return exp(-d*d/(wd*wd));}
void main(){vec4 a=IV*vec4(uv*2.-1.,1,1);vec3 d=normalize(a.xyz/a.w-eye);vec3 c;float t=(0.-eye.y)/d.y;vec3 p=eye+d*t;vec3 S=SUNI*.9;
 vec3 sk=mix(vec3(.60,.84,1.05)*2.3,vec3(.07,.25,.66)*1.9,clamp(d.z*2.2,0.,1.));float cz=nz(vec3(d.x/max(d.z,.03)*.05+T*.002,1./max(d.z,.03)*.05,.4))*.6+textureLod(N3,vec3(d.x/max(d.z,.03)*.13,1./max(d.z,.03)*.13,.2),0.).g*.4;sk=mix(sk,vec3(1.9),smoothstep(.52,.72,cz)*smoothstep(.02,.16,d.z)*.85);
 float wh=.012*sin(p.x*19.+T*2.)+.008*sin(p.x*41.-T*3.)+.075*exp(-pow((p.x-fx)/.28,2.))*(1.+.9*smoothstep(1.,3.6,p.x));
 if(d.y<=0.||p.z>wh){c=sk;if(d.z<0.){float ts=(0.-eye.z)/d.z;if(ts>0.){vec3 q=eye+d*ts;if(q.x>5.0+(nz(vec3(q.xy*.2,.1))-.5)*1.2){c=mix(vec3(.10,.16,.045),vec3(.24,.21,.10),nz(vec3(q.xy*.8,.2)))*4.2;c=mix(c,vec3(.55,.44,.28)*4.2,smoothstep(5.5,5.1,q.x));}else{float n=(nz(vec3(q.xy*1.6,T*.03))-.5)*exp(-ts*.05),m=(textureLod(N3,vec3(q.xy*4.5,T*.07),0.).b-.5)*exp(-ts*.16);vec3 N=normalize(vec3(n*.5+m*.35,m*.4,1.));float F=.02+.98*pow(1.-max(dot(N,-d),0.),5.);c=mix(vec3(.01,.14,.22),vec3(.05,.36,.36),smoothstep(1.,4.6,q.x))*2.4*(1.-F)+F*sk;c+=S*pow(max(dot(reflect(d,N),sun),0.),240.)*2.;float x=q.x-fx-(q.y*q.y)*.010;c+=vec3(.25,1.5,1.7)*1.6*exp(-x*x/.012)+vec3(.05,.6,.7)*exp(-abs(x)*3.5);for(int i=0;i<ni;i++){float y=q.x-iso[i]-(q.y*q.y)*.010;c+=vec3(.2,.8,.9)*.30*exp(-y*y/.0016);}}c=mix(c,sk,1.-exp(-ts*.010));}}}
 else{float b=bed(p.xy);if(p.z<b){float dz=b-p.z;float l=p.z*3.2+nz(vec3(p.x*.12,p.z*.3,.5))*3.;vec3 e=mix(vec3(.30,.20,.12),vec3(.17,.115,.08),smoothstep(.2,.8,fract(l)));e=mix(e,vec3(.40,.31,.20),smoothstep(.75,.80,fract(l*.5)));e*=.65+.7*textureLod(N3,vec3(p.xz*.9,.3),0.).b;e=mix(vec3(.62,.50,.32),e,smoothstep(.0,.09,dz));c=e*2.6*exp(-dz*.30);}
  else{vec3 T_=vec3(1),L=vec3(0);const int K=56;float mx=9.;float dt=mx/float(K);float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));vec3 q=p;bool hit=false;
   for(int i=0;i<K;i++){q=p+d*dt*(float(i)+j);float bb=bed(q.xy);if(q.z<bb){vec3 e=vec3(.34,.28,.18)*(.5+.8*textureLod(N3,vec3(q.xy*1.1,.3),0.).b);float ca=pow(textureLod(N3,vec3(q.xy*1.5,T*.12),0.).b,3.)*3.;vec3 lt=exp(q.z*vec3(.95,.36,.24));L+=T_*e*(lt*3.2*(1.+ca*exp(q.z*1.6))+vec3(.1,1.1,1.25)*col(q)*2.4);hit=true;break;}
    if(q.z>.16)break;vec3 lt=exp(min(q.z,0.)*vec3(1.05,.40,.25));float ray=.75+.6*smoothstep(.45,.7,textureLod(N3,vec3((q.x-q.z*.35)*.55,q.y*.4,T*.03),0.).r)*exp(q.z*.45);vec3 sc=vec3(.012,.19,.30)*lt*ray*2.0+vec3(.002,.018,.04);float w=col(q);sc+=vec3(.10,1.05,1.25)*w*1.05;vec3 ex=vec3(.62,.24,.17);vec3 z=exp(-ex*dt);L+=T_*sc*(1.-z)/ex*1.0;T_*=z;}
   c=L+T_*vec3(.01,.07,.12);float ed=smoothstep(.035,.0,wh-p.z);c+=ed*vec3(.7,1.1,1.1);for(int i=0;i<ni;i++){float y=p.x-iso[i];c+=vec3(.25,.9,1.)*.55*exp(-y*y/.00030)*step(.35,fract(p.z*4.));}float y=p.x-fx;c+=vec3(.5,1.7,1.9)*1.1*exp(-y*y/.0011);}}
 o=vec4(c,1);}'''
CF=sh.CF.replace("uniform float tj,seed;","uniform float tj,seed;uniform sampler2D DT;").replace("t1=min(t1,38000.);","t1=min(t1,45000.);{float zz=textureLod(DT,uv,0.).r;if(zz<1.){vec4 q=IV*vec4(uv*2.-1.,zz*2.-1.,1);t1=min(t1,length(q.xyz/q.w-eye));}}")

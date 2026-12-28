"""Texturas PBR del F-15 (lineas de panel, remaches, suciedad, marcas). Proyeccion planar superior/inferior y lateral."""
import cairocffi as C,numpy as np,cv2,math
S0=9.72;PX=208.
rng=np.random.default_rng(3)
def canvas(w,h):
    s=C.ImageSurface(C.FORMAT_A8,w,h);return s,C.Context(s)
def arr(s): s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(s.get_height(),s.get_stride())[:,:s.get_width()].astype('f4')/255
def noise(h,w,oct,sc):
    o=np.zeros((h,w),'f4');a=1
    for k in range(oct):
        m=sc*2**k;o+=a*cv2.resize(rng.standard_normal((max(2,int(m*h/w)),m)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC);a*=.55
    return o/o.std()
def tile(A):return A
class T:
    def __init__(s,yr,name):
        s.y0,s.y1=yr;s.W=4096;s.H=int((yr[1]-yr[0])*PX);s.name=name
        s.L,s.cl=canvas(s.W,s.H);s.R,s.cr=canvas(s.W,s.H);s.K,s.ck=canvas(s.W,s.H);s.Q,s.cq=canvas(s.W,s.H);s.P=np.zeros((s.H,s.W),'f4')
    def m(s,st,y): return ((st+.02)*PX,(y-s.y0)*PX)      # x textura = estacion s
    def line(s,pts,w=2.4,riv=True):
        p=[s.m(*q) for q in pts];s.cl.set_line_width(w);s.cl.move_to(*p[0]);[s.cl.line_to(*q) for q in p[1:]];s.cl.stroke()
        if riv:
            for a,b in zip(p[:-1],p[1:]):
                d=math.hypot(b[0]-a[0],b[1]-a[1]);n=int(d/9)
                if n<1:continue
                nx,ny=-(b[1]-a[1])/d*6,(b[0]-a[0])/d*6
                for i in range(n):
                    f=(i+.5)/n
                    for g in(1,-1): s.cr.arc(a[0]+(b[0]-a[0])*f+nx*g,a[1]+(b[1]-a[1])*f+ny*g,1.35,0,7);s.cr.fill()
    def rect(s,a,b,c,d,**k): s.line([(a,c),(b,c),(b,d),(a,d),(a,c)],**k)
    def tint(s,a,b,c,d,v):
        (x0,y0),(x1,y1)=s.m(a,min(c,d)),s.m(b,max(c,d));s.P[max(0,int(y0)):max(0,int(y1)),max(0,int(x0)):max(0,int(x1))]+=v
    def save(s,streak):
        l=arr(s.L);r=arr(s.R);h=1-np.clip(cv2.GaussianBlur(l,(0,0),.9)*1.3+cv2.GaussianBlur(r,(0,0),.7)*.55,0,1)
        n=noise(s.H,s.W,8,6)
        d=cv2.GaussianBlur(l,(0,0),5)*2.6
        x=rng.random((s.H,s.W),'f4');x=(x>.9994).astype('f4')*rng.random((s.H,s.W),'f4');k=np.zeros((1,241),'f4');k[0,:121]=np.exp(-np.arange(121)[::-1]/45.) # mancha hacia atras
        st=cv2.filter2D(x+l*.05*rng.random((s.H,s.W),'f4'),-1,k[:,::-1]);st=cv2.GaussianBlur(st,(0,0),1.6);st/=np.percentile(st,99.5)
        dirt=np.clip(d*.55+st*.42*streak+np.clip(n*.16+.08,0,1),0,1)
        mk=np.clip(.5+arr(s.K)*.5-arr(s.Q)*.5,0,1);pt=np.clip(.5+s.P+cv2.GaussianBlur(n,(0,0),3)*.05,0,1)
        o=(np.stack([h,dirt,mk,pt],-1)*255).astype(np.uint8);np.save(f'tex_{s.name}.npy',o)
def star(c,x,y,r,rot=0):
    for k in range(10):
        a=rot-math.pi/2+k*math.pi/5;q=r if k%2==0 else r*.4;(c.move_to if k==0 else c.line_to)(x+q*math.cos(a),y+q*math.sin(a))
    c.close_path()
def insig(t,s,y,r):
    x,yy=t.m(s,y);r*=PX;c=t.cq
    c.set_line_width(r*.13);c.arc(x,yy,r,0,7);c.stroke();star(c,x,yy,r*.9);c.fill()
    for g in(-1,1): c.rectangle(x+(r*1.05 if g>0 else -r*2.0),yy-r*.25,r*.95,r*.5);c.stroke()
def text(t,s,y,txt,sz,flip=1,rot=0,dark=True):
    c=t.cq if dark else t.ck;c.save();c.translate(*t.m(s,y));c.rotate(rot);c.scale(1,flip);c.select_font_face('Liberation Sans Narrow',0,1);c.set_font_size(sz*PX);e=c.text_extents(txt);c.move_to(-e[2]/2,e[3]/2);c.show_text(txt);c.restore()
le=lambda y:7.95+(y-1.75)
def wing(t,bot):
    for g in(1,-1):
        for f in(.14,.36,.58,.72):
            t.line([(le(y)+(14.5-le(y))*f if y<5.7 else 11.92+(y-5.72)*1.75+(14.25-11.92-(y-5.72)*1.75)*f,g*y) for y in np.linspace(2.05,6.45,12)])
        for y in(2.9,3.8,4.7,5.6): t.line([(le(y)+.05,g*y),(14.45,g*y)])
        t.rect(12.95,14.45,g*2.15,g*4.05,w=4);t.rect(12.95,14.4,g*4.12,g*5.65,w=4)     # flap y aleron
        ys=np.linspace(2.05,6.3,5)
        for i in range(4):
            for f0,f1 in((.14,.36),(.36,.58),(.58,.72)):
                a=le(min(ys[i],5.7));t.tint(a+(14.5-a)*f0,a+(14.5-a)*f1,g*ys[i],g*ys[i+1],rng.uniform(-.13,.13))
        t.tint(12.95,14.45,g*2.15,g*4.05,.10);t.tint(12.95,14.4,g*4.12,g*5.65,-.08)
        t.line([(15.35+(y-1.85)*1.15+.35,g*y) for y in(2.0,4.2)]);t.line([(17.9,g*2.0),(18.6,g*4.25)]);t.line([(16.4,g*2.6),(18.6,g*2.6)]);t.line([(17.2,g*3.4),(18.9,g*3.4)])
        for k in range(26):
            a=rng.uniform(8.6,14);y=rng.uniform(2.1,5.6)
            if a>le(y)+.4: w,hh=rng.uniform(.1,.4),rng.uniform(.08,.25);t.rect(a,a+w,g*y,g*(y+hh),w=1.7);t.tint(a,a+w,g*y,g*(y+hh),rng.uniform(-.12,.12))
t=T((-6.6,6.6),'top');wing(t,0)
for s in(2.0,2.9,7.9,9.0,10.2,11.4,12.6,13.6,14.6,15.6,16.5,17.2): t.line([(s,-1.95),(s,1.95)])
for y in(.42,.95,1.45,1.93): t.line([(7.4,y),(17,y)]);t.line([(7.4,-y),(17,-y)])
t.rect(8.6,10.9,-.38,.38,w=4.5);t.tint(8.6,10.9,-.38,.38,.09)                       # aerofreno
for i in range(11):
    for a,b in((.42,.95),(.95,1.45),(1.45,1.93)):
        for g in(1,-1): t.tint(7.4+i*.9,8.3+i*.9,g*a,g*b,rng.uniform(-.14,.14))
for g in(1,-1):
    t.rect(5.9,6.9,g*.95,g*1.7,w=3);[t.line([(7.0+i*.07,g*1.05),(7.0+i*.07,g*1.62)],w=2.5,riv=False) for i in range(9)]
insig(t,11.6,4.15,.52)
text(t,12.0,-4.2,'PANAMA',.62,1,-math.pi/2)
t.save(1.)
t=T((-6.6,6.6),'bot');wing(t,1)
for s in(1.9,2.8,3.4,5.0,6.2,7.4,8.8,10.0,11.3,12.5,13.7,14.9,16.0,17.1): t.line([(s,-1.8),(s,1.8)])
for y in(.3,.75,1.3,1.78): t.line([(7,y),(17,y)]);t.line([(7,-y),(17,-y)])
t.rect(3.5,5.2,-.33,.33,w=5)
for g in(1,-1):
    t.rect(10.4,12.7,g*.95,g*1.72,w=5);t.tint(10.4,12.7,g*.95,g*1.72,-.10);t.rect(13.2,16.4,g*.35,g*1.2,w=4)
    for i in range(10):
        for a,b in((0,.75),(.75,1.3),(1.3,1.78)): t.tint(7+i,8+i,g*a,g*b,rng.uniform(-.13,.13))
insig(t,11.6,-4.15,.52);text(t,11.9,4.75,'PANAMA',.46,-1,math.pi/2)
t.save(1.6)
t=T((-2.,4.2),'side')   # y = z
for s in(1.2,2.0,2.9,3.5,4.5,5.4,6.4,7.2,8.2,9.4,10.6,11.8,13,14.2,15.4,16.6): t.line([(s,-.95),(s,.75)])
for z in(-.62,-.3,.05,.32): t.line([(1.2,z),(17,z)])
for i in range(15):
    for a in(-.95,-.62,-.3,.05,.32): t.tint(1.2+i*1.05,2.25+i*1.05,a,a+.33,rng.uniform(-.13,.13))
for f in(.18,.5,.78): t.line([(13.75+(z-.25)*.76+f*(3.4-(z-.25)*.58),z) for z in(.3,3.4)])
for z in(.9,1.6,2.3,2.95): t.line([(13.75+(z-.25)*.76,z),(17.6,z)])
t.line([(3.0,.42),(4.0,.66),(6.9,.80)],w=5);t.line([(4.02,.6),(4.02,1.2)],w=7,riv=False);t.line([(3.25,.6),(4.02,1.12)],w=1,riv=False)
insig(t,2.35,-.12,.24);text(t,16.25,1.75,'FF',.80,-1);text(t,16.5,1.05,'AF 84-015',.30,-1)
x0,y0=t.m(15.8,2.98);t.ck.rectangle(x0,y0,2.4*PX,.28*PX);t.ck.fill()
text(t,3.6,.28,'015',.22,-1)
t.save(1.1)

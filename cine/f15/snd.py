import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
import re
S=48000;D=15;n=S*D;t=np.arange(n)/S;g=np.random.default_rng(3)
def sm(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*x*(x*(x*6-15)+10)
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=S,output='sos'),x)
lp=lambda x,a:sosfilt(butter(2,a,'low',fs=S,output='sos'),x)
AB=.62+.38*sm(6.2,6.9,t)*(1-sm(9.2,9.8,t)*.5)+.19*sm(12.2,12.9,t)
G=.12+.9*sm(7.2,8,t)*(1-sm(8.9,9.7,t))+.5*sm(2.4,3,t)*(1-sm(5.4,6,t))+.55*sm(10,10.7,t)*(1-sm(11.8,12.4,t))
mod=1+.5*lp(g.normal(size=n),14)/lp(g.normal(size=n),14).std()*.5
def ch(k):
    N=lambda:g.normal(size=n)
    low=bp(N(),28,130);mid=bp(N(),130,900);hi=bp(N(),1200,6500)
    cr=np.maximum(lp(N(),60)/.05-1.0,0)*bp(N(),200,2500)          # crepitar del posquemador
    wind=bp(N(),350,2600)*(.25+1.1*G)
    x=low*2.4*AB**1.5+mid*1.1*AB*mod+hi*.16*AB+cr*.5*AB**2+wind*.35
    return x/x.std()
L,R=ch(0),ch(1);C=ch(2);f=1850+160*np.interp(t,[0,2.3,6.5,9,12.5,15],[0,.2,1,.4,1,1.2]);ph=2*np.pi*np.cumsum(f)/S
wh=(np.sin(ph)+.5*np.sin(ph*1.507)+.3*np.sin(ph*2.01))*.05*(1+.3*np.sin(t*2.1))
sub=np.sin(2*np.pi*np.cumsum(46+6*AB)/S)*.25*AB
o=np.stack([L*.55+C*.6+wh+sub,R*.55+C*.6+wh*.9+sub],1)*(.65+.35*AB)[:,None]
for i in range(12):
    for s in(0,1):
        a=int((10.15+i*.15)*S);m=int(.45*S);q=np.arange(m)/S;b=(g.normal(size=m)*np.exp(-q*22)*1.6+bp(g.normal(size=m),500,5000)*np.exp(-q*7)*1.2)
        o[a:a+m,s]+=b*1.3;o[a:a+m,1-s]+=b*.4
# paso por la nube
o*=(1-.35*np.exp(-((t-6.55)/.3)**2))[:,None]
o=np.tanh(o*.34)*.85;o*=(sm(0,.5,t)*(1-sm(14.3,15,t)))[:,None];wavfile.write('a.wav',S,(o*32000).astype('i2'));print(np.abs(o).max(),np.sqrt((o**2).mean()))

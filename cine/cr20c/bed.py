"""Cama de sonido por escena: turbinas, viento, mar, rugido de la ola, crujido del buque. python bed.py job.json salida.wav segundos"""
import numpy as np,json,sys
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
S=48000;J=json.load(open(sys.argv[1]));D=float(sys.argv[3]);n=int(S*D);t=np.arange(n)/S;g=np.random.default_rng(6)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=S,output='sos'),x);lp=lambda x,a:sosfilt(butter(2,a,'low',fs=S,output='sos'),x)
def nm(x):return x/(np.abs(x).std()*3+1e-9)
N=lambda:g.normal(size=n)
def st(f):return np.stack([f(),f()],1)
slow=lambda f:np.clip(.6+.5*nm(lp(N(),f)),.15,1.4)
sea=st(lambda:nm(bp(N(),250,3800))*slow(.6)*.5+nm(bp(N(),60,300))*.5);wind=st(lambda:nm(bp(N(),180,900))*slow(.9))
jet=st(lambda:nm(bp(N(),60,700))*.9+nm(bp(N(),1500,6000))*.22);ph=2*np.pi*np.cumsum(1250+60*np.sin(t*.8))/S;jet+=((np.sin(ph)+.4*np.sin(ph*1.503))*.05)[:,None]
roar=st(lambda:nm(bp(N(),32,160))*1.1+nm(bp(N(),160,1400))*.7*slow(7)+nm(bp(N(),1400,7000))*.25*slow(9));under=st(lambda:nm(lp(N(),180)))
creak=nm(bp(N(),180,420)*np.maximum(np.sin(2*np.pi*.7*t),0)**6)[:,None]*np.ones((1,2))
M=[dict(jet=.8,sea=.35),dict(jet=.35,wind=.5,sea=.2),dict(sea=.6,wind=.3,creak=.25),dict(sea=.55,creak=.45),dict(under=.8,sea=.12),dict(wind=.5,sea=.4,roar=.35),dict(roar=(.35,1.1),sea=.4),dict(roar=.55,sea=.6),dict(roar=(.7,1.4)),dict(sea=(.8,.25),wind=.4),dict(roar=.45,wind=.45),dict(jet=.8,sea=.35)]
T=dict(jet=jet,sea=sea,wind=wind,roar=roar,under=under,creak=creak);o=np.zeros((n,2));E={k:np.zeros(n) for k in T};sc=J['scenes']
for i,(s,m) in enumerate(zip(sc,M)):
    a=int(s['start']*S);b=int((sc[i+1]['start'] if i+1<len(sc) else D)*S)
    for k,v in m.items():v=v if isinstance(v,tuple) else (v,v);E[k][a:b]=np.linspace(v[0],v[1],b-a)
k=np.hanning(int(.12*S));k/=k.sum()
from scipy.signal import fftconvolve
for q in T:
    e=np.r_[np.full(len(k),E[q][0]),E[q],np.full(len(k),E[q][-1])];o+=T[q]*fftconvolve(e,k,'same')[len(k):len(k)+n,None]
o=np.tanh(o*.8);wavfile.write(sys.argv[2],S,(o*.8*32767).astype('i2'))

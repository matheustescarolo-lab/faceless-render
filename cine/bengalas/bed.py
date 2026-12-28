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
def beep(f,p,d):return (np.sin(2*np.pi*f*t)*((t%p)<d))[:,None]*np.ones((1,2))
rk=st(lambda:nm(bp(N(),90,900))*1.0+nm(bp(N(),900,7000))*.5*slow(9));lock=beep(1150,.16,.09)*.22;alarm_=beep(820,.3,.15)*.20;fz=st(lambda:nm(bp(N(),1800,9000))*slow(14)*.7+nm(bp(N(),200,900))*.4);tone=(np.sin(2*np.pi*(640+18*np.sin(2*np.pi*9*t))*t)*.10)[:,None]*np.ones((1,2))
M=[dict(rk=.8,jet=.4),dict(tone=.9,under=.5,rk=.2),dict(alarm_=.9,jet=.45),dict(jet=.9,fz=.7),dict(fz=.95,wind=.35),dict(jet=(1.,.3),wind=(.3,.8)),dict(lock=.9,tone=.5,under=.5),dict(rk=(.9,0.),wind=.4),dict(lock=.6,tone=.4,under=.5),dict(jet=1.1,fz=.5),dict(rk=.8,jet=.4)]
T=dict(jet=jet,sea=sea,wind=wind,roar=roar,under=under,creak=creak,rk=rk,lock=lock,alarm_=alarm_,fz=fz,tone=tone);o=np.zeros((n,2));E={k:np.zeros(n) for k in T};sc=J['scenes']
for i,(s,m) in enumerate(zip(sc,M)):
    a=int(s['start']*S);b=int((sc[i+1]['start'] if i+1<len(sc) else D)*S)
    for k,v in m.items():v=v if isinstance(v,tuple) else (v,v);E[k][a:b]=np.linspace(v[0],v[1],b-a)
k=np.hanning(int(.12*S));k/=k.sum()
from scipy.signal import fftconvolve
for q in T:
    e=np.r_[np.full(len(k),E[q][0]),E[q],np.full(len(k),E[q][-1])];o+=T[q]*fftconvolve(e,k,'same')[len(k):len(k)+n,None]
a=int((sc[7]['start']+(.62-sc[7]['t0'])/sc[7].get('k',1))*S);m=int(2.2*S);q=np.arange(m)/S;ex=nm(lp(g.normal(size=m),420))*np.exp(-q*2.6)*1.6+np.sin(2*np.pi*np.cumsum(70*np.exp(-q*3)+30)/S)*np.exp(-q*3)*.9+g.normal(size=m)*np.exp(-q*26)*.6;m=min(m,n-a);o[a:a+m]+=ex[:m,None]*1.25
for q0 in (np.arange(6)*.22+.04)/sc[3].get('k',1)+sc[3]['start']:
    a=int(q0*S);m=int(.4*S);q=np.arange(m)/S;o[a:a+m]+=((g.normal(size=m)*np.exp(-q*30)*.9)+nm(lp(g.normal(size=m),500))*np.exp(-q*11)*.6)[:,None]
o=np.tanh(o*.8);wavfile.write(sys.argv[2],S,(o*.8*32767).astype('i2'))

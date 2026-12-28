"""ritmo.py job.json voice.wav salida_dir 'g0,g1,...'  -> pausas con intencion: corrido entre frases ligadas, silencio antes del remate"""
import json,sys,numpy as np
from scipy.io import wavfile
j=json.load(open(sys.argv[1]));sr,v=wavfile.read(sys.argv[2]);v=v.astype('f4')/32768;v=v if v.ndim==1 else v.mean(1);out=sys.argv[3];G=[float(x) for x in sys.argv[4].split(',')];W=j['words'];S=j['scenes'];FPS=j['fps']
h=int(.01*sr);e=np.sqrt(np.convolve(v**2,np.ones(h)/h,'same'));on=e>10**(-36/20)
def lim(a,b):
    i=np.flatnonzero(on[int(a*sr):int(b*sr)]);return a+i[0]/sr,a+i[-1]/sr
parts=[];t=.05;parts.append(np.zeros(int(t*sr),'f4'));newW=[];st=[];fd=int(.012*sr)
for k,s in enumerate(S):
    a=s['start'];b=S[k+1]['start'] if k+1<len(S) else len(v)/sr;ws=[w for w in W if a-.06<=w['start']<b-.06];lo=max(ws[0]['start']-.12,0);hi=min(ws[-1]['end']+.35,(S[k+1]['start']+.12) if k+1<len(S) else len(v)/sr);nx=[w['start'] for w in W if w['start']>ws[-1]['start']]
    if nx:hi=min(hi,nx[0]-.02)
    lo,hi=lim(lo,hi);lo=max(lo-.03,0);hi+=.05;st.append(max(t-.04,0) if k else 0.)
    # silencios internos: comas cortas
    m=on[int(lo*sr):int(hi*sr)];i=np.flatnonzero(np.diff(np.r_[1,m.astype(int),1]));cut=[];
    for p,q in zip(i[::2],i[1::2]):
        d=(q-p)/sr
        if d>.17:cut.append((lo+p/sr+.07,lo+q/sr-.06))
    seg=[];c=lo
    for p,q in cut:seg.append((c,p));c=q
    seg.append((c,hi));mp=[];
    for p,q in seg:
        x=v[int(p*sr):int(q*sr)].copy();x[:fd]*=np.linspace(0,1,fd);x[-fd:]*=np.linspace(1,0,fd);mp.append((p,q,t));parts.append(x);t+=len(x)/sr
    def f(z):
        for p,q,n in mp:
            if z<=q:return n+max(z-p,0)
        return mp[-1][2]+mp[-1][1]-mp[-1][0]
    for w in ws:newW.append({**w,'start':round(f(w['start']),3),'end':round(f(w['end']),3)})
    g=G[k] if k<len(G) else .06;parts.append(np.zeros(int(g*sr),'f4'));t+=int(g*sr)/sr
x=np.concatenate(parts);T=len(x)/sr;fs=[round(a*FPS) for a in st]+[round(T*FPS)]
for k,s in enumerate(S):s.update(start=round(fs[k]/FPS,4),frames=fs[k+1]-fs[k],duration=(fs[k+1]-fs[k])/FPS)
j['words']=newW;json.dump(j,open(out+'/job.json','w'),ensure_ascii=False,indent=1);wavfile.write(out+'/voice.wav',sr,(np.clip(x,-1,1)*32767).astype('i2'));print(round(T,2),[(s['shot'],s['frames']) for s in S])

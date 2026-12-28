"""toma.py entrada.wav lineas.json salida.wav [pausa] : ubica las lineas en una toma completa y deja pausas claras entre ellas"""
import json,sys,subprocess,numpy as np
from scipy.io import wavfile
SR=48000;L=json.load(open(sys.argv[2]))['lineas'];P=float(sys.argv[4]) if len(sys.argv)>4 else .45
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,'f4').copy()
h=480;r=np.array([np.sqrt((x[i:i+960]**2).mean()) for i in range(0,len(x)-960,h)]);on=r>np.percentile(r,95)*.045
sil=[];i=0
while i<len(on):
    if not on[i]:
        j=i
        while j<len(on) and not on[j]:j+=1
        if j-i>=9:sil.append((i/100,j/100))
        i=j
    else:i+=1
a0=np.flatnonzero(on)[0]/100;a1=np.flatnonzero(on)[-1]/100;S=[s for s in sil if s[0]>a0 and s[1]<a1];w=np.array([len(l) for l in L],float);c=np.cumsum(w)/w.sum();voz=(a1-a0)-sum(b-a for a,b in S)
# programacion dinamica: silencio largo + posicion acorde al numero de letras
def hab(t):return (t-a0)-sum(min(b,t)-a for a,b in S if a<t)
n=len(L)-1;cost=np.full((n+1,len(S)+1),1e9);cost[0,0]=0;bk={}
for k in range(1,n+1):
    for q in range(k,len(S)+1):
        a,b=S[q-1];d=abs(hab(a)/voz-c[k-1])*70-min(b-a,.8)*3.0;z=int(np.argmin(cost[k-1,:q]));cost[k,q]=cost[k-1,z]+d;bk[k,q]=z
q=int(np.argmin(cost[n]));cut=[]
for k in range(n,0,-1):cut.append(S[q-1]);q=bk[k,q]
cut=cut[::-1];E=[a0]+[b for _,b in cut];F=[a for a,_ in cut]+[a1];out=[np.zeros(int(.06*SR),'f4')];seg=[];t=.06
for k,(a,b) in enumerate(zip(E,F)):
    y=x[int(max(a-.03,0)*SR):int((b+.09)*SR)].copy();f=int(.01*SR);y[:f]*=np.linspace(0,1,f);y[-3*f:]*=np.linspace(1,0,3*f);p=P if k<len(L)-1 else .2;out+=[y,np.zeros(int(p*SR),'f4')];seg.append((round(t,2),round(t+len(y)/SR,2)));t+=len(y)/SR+p
y=np.concatenate(out);wavfile.write('/tmp/_t.wav',SR,y)
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_t.wav','-af','highpass=f=65,acompressor=threshold=0.14:ratio=2:attack=8:release=160:makeup=1.3,loudnorm=I=-15:TP=-1.5:LRA=11','-ar',str(SR),'-ac','1',sys.argv[3]],check=True)
print(sys.argv[1].split('/')[-1],'original: pausas entre tomas',[round(b-a,2) for a,b in cut],'| habla',round(voz,1),'s | final',round(t,1),'s | duraciones',[round(b-a,1) for a,b in seg])
# tiempos por palabra (reparto por letras dentro de lo que suena de verdad)
W=[];G=[]
for k,(l,(s0,s1)) in enumerate(zip(L,seg)):
    a,b=E[k],F[k];idx=[i for i in range(int(a*100),min(int(b*100)+1,len(on))) if on[i]];ws=l.split();u=np.cumsum([0]+[len(z.strip('¿?¡!.,:'))+1.2 for z in ws]);u=u/u[-1]*(len(idx)-1);tt=[s0+.03+idx[int(q)]/100-a for q in u]
    for m,z in enumerate(ws):W.append(dict(text=z,start=round(tt[m],3),end=round(max(tt[m+1]-.02,tt[m]+.05),3),e=k))
    G.append(dict(e=k,a=s0,b=s1))
json.dump(dict(words=W,frag=G,total=len(y)/SR),open(sys.argv[3].replace('.wav','.json'),'w'),ensure_ascii=False)

"""arma_voz.py direccion.json carpeta nombre voz salida_dir : junta los fragmentos dirigidos con sus pausas; da voice.wav y words por escena"""
import json,sys,subprocess,numpy as np
from scipy.io import wavfile
D=json.load(open(sys.argv[1]));C,n,v,out=sys.argv[2:6];SR=48000;WB=json.load(open(f'{C}/{n}__{v}.json'))
def load(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,'f4').copy()
X=[load(f'{C}/{n}__{v}__{k:02d}.mp3') for k in range(len(D))];parts=[np.zeros(int(.05*SR),'f4')];t=.05;W=[];F=[]
for k,(x,d) in enumerate(zip(X,D)):
    h=int(.01*SR);e=np.sqrt(np.convolve(x**2,np.ones(h)/h,'same'));i=np.flatnonzero(e>max(e)*.018);a=max(i[0]-int(.02*SR),0);b=min(i[-1]+int(.07*SR),len(x));y=x[a:b].copy();f=int(.012*SR);y[:f]*=np.linspace(0,1,f);q=int(.05*SR);y[-q:]*=np.linspace(1,0,q)
    F.append(dict(e=d['e'],a=t,b=t+len(y)/SR));T=d['t'].split();w=WB[k] or [];L=len(T)
    for m,z in enumerate(T):
        if len(w)==L:s0,s1=w[m][1],w[m][2]
        else:u=np.cumsum([0]+[len(q)+1 for q in T])/sum(len(q)+1 for q in T);s0=a/SR+u[m]*len(y)/SR;s1=a/SR+u[m+1]*len(y)/SR
        W.append(dict(text=z,start=round(max(t+s0-a/SR,t),3),end=round(min(t+s1-a/SR,t+len(y)/SR),3),e=d['e']))
    parts+= [y,np.zeros(int(d['g']*SR),'f4')];t+=len(y)/SR+int(d['g']*SR)/SR
x=np.concatenate(parts);wavfile.write(out+'/seca.wav',SR,x)
FX="highpass=f=70,equalizer=f=170:t=q:w=1.1:g=2,equalizer=f=3300:t=q:w=1.4:g=1.5,deesser=i=0.35,acompressor=threshold=0.14:ratio=2:attack=8:release=160:makeup=1.4,aecho=0.9:0.4:31|53:0.05|0.03,loudnorm=I=-16:TP=-1.5:LRA=12"
subprocess.run(['ffmpeg','-v','error','-y','-i',out+'/seca.wav','-af',FX,'-ar',str(SR),'-ac','1',out+'/voice.wav'],check=True);json.dump(dict(words=W,frag=F,total=len(x)/SR),open(out+'/voz.json','w'),ensure_ascii=False);print(v,n,round(len(x)/SR,1),'s')

import subprocess,sys,json
import numpy as np
v=sys.argv[1]; w,h=108,192
r=subprocess.run(['ffmpeg','-v','error','-i',v,'-vf',f'scale={w}:{h},format=gray','-f','rawvideo','-'],capture_output=True).stdout
f=np.frombuffer(r,np.uint8).reshape(-1,h,w)[:,44:150].astype(np.int16)   # sin subtitulos
d=np.abs(f[1:]-f[:-1]).mean((1,2)); med=np.median(d)
sp=[i+1 for i in range(len(d)) if d[i]>max(4,6*med)]
print('cuadros',len(f),'cambio tipico',round(float(med),2),'saltos',[round(i/24,2) for i in sp])
if len(sys.argv)>2:
    c=[round(s['start'],2) for s in json.load(open(sys.argv[2]))['scenes']][1:]; print('cortes de escena',c); print('saltos fuera de un corte',[round(i/24,2) for i in sp if min(abs(i/24-x) for x in c)>0.1])

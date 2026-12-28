"""arma_job.py nombre voz : direccion -> voice.wav + job.json con tomas estiradas (k) al ritmo de la voz"""
import json,subprocess,sys,os,re
n,v=sys.argv[1:3];d={'tsunami':'tsu','bengalas':'ben'}[n];P=f'/home/claude/{d}';D=json.load(open(f'/home/claude/faceless-factory/work/voz/{n}.json'))
for x in D:x['g']=round(max(x['g']*.76,.08),2) if x['g']>.25 else x['g']
os.makedirs(f'{P}/r3',exist_ok=True);json.dump(D,open('/tmp/dir.json','w'),ensure_ascii=False);print(subprocess.run(['python3','/home/claude/tsu/arma_voz.py','/tmp/dir.json','/tmp/vz',n,v,f'{P}/r3'],capture_output=True,text=True).stdout)
A=json.load(open(f'{P}/r3/voz.json'));J=json.load(open(f'{P}/job.json'));S=J['scenes'];FPS=24
OLD={'tsu':[59,74,62,51,62,92,65,72,47,71,53,50],'ben':[80,66,56,35,90,84,72,39,74,60,39]}[d];order=[0,1,2,3,4,5,6,7,11,8,9,10] if d=='tsu' else list(range(11))
st=[0 if i==0 else round((min(f['a'] for f in A['frag'] if f['e']==e)-.10)*FPS) for i,e in enumerate(order)]+[round(A['total']*FPS)]
for i,s in enumerate(S):
    fr=st[i+1]-st[i];s.update(start=round(st[i]/FPS,4),frames=fr,duration=fr/FPS,k=min(1.,OLD[i]/fr))
S[-1]['k']=S[0]['k'];L=S[-1]['duration']*S[0]['k']
if d=='ben':S[7]['t0']=-.18;S[3]['k']=max(S[3]['k'],.6)
J['words']=[{k:w[k] for k in('text','start','end')} for w in A['words']]
json.dump(J,open(f'{P}/r3/job.json','w'),ensure_ascii=False,indent=1)
f,pat=(f'{P}/shots.py',r'carrera\(t-[\d./]+\)') if d=='tsu' else (f'{P}/render.py',r'i,t=0,t-[\d./]+')
t=open(f).read();t,c=re.subn(pat,(f'carrera(t-{L:.5f})' if d=='tsu' else f'i,t=0,t-{L:.5f}'),t);assert c==1;open(f,'w').write(t)
f=f'{P}/render.py';t=open(f).read();t=t.replace("s['t0']+k/FPS)","s['t0']+k/FPS*s.get('k',1.))");open(f,'w').write(t)
print(round(A['total'],1),[(s['shot'],s['frames'],round(s['k'],2)) for s in S])

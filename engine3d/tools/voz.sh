# voz.sh <run de voice_job> <id> [id...]  baja job.json, voice.wav y storyboard.json a /tmp/v/<id> y lista palabras con su segundo
F=https://github.com/matheustescarolo-lab/faceless-factory.git; r=$1; shift; rm -rf /tmp/vf; git init -q /tmp/vf; cd /tmp/vf
for i in "$@"; do git fetch -q --depth 1 $F refs/heads/vj-$i-$r || exit 1; mkdir -p /tmp/v/$i; for f in job.json voice.wav storyboard.json; do git show FETCH_HEAD:$f > /tmp/v/$i/$f; done
python3 -c "
import json;j=json.load(open('/tmp/v/$i/job.json'));print('== $i')
for k,s in enumerate(j['scenes']): print(k,s['params'].get('scene'),s['frames'],' '.join(f\"{w['text']}@{w['start']-s['start']:.1f}\" for w in j['words'] if s['start']-0.05<=w['start']<s['start']+s['duration']-0.05))"; done

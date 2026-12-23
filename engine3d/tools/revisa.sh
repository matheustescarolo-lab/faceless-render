# revisa.sh <rama final-...> <id>: baja el video terminado, busca saltos fuera de los cortes y hace una hoja con 3 cuadros por escena
R=https://github.com/matheustescarolo-lab/faceless-render.git; D=$(cd "$(dirname "$0")" && pwd); mkdir -p /tmp/out; rm -rf /tmp/vr; git init -q /tmp/vr; cd /tmp/vr; git fetch -q --depth 1 $R refs/heads/$1 && git show FETCH_HEAD:final.mp4 > /tmp/out/$2.mp4 || exit 1
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv=p=0 /tmp/out/$2.mp4; ffmpeg -v info -i /tmp/out/$2.mp4 -af volumedetect -vn -f null - 2>&1 | grep mean_volume
python3 $D/saltos.py /tmp/out/$2.mp4 /tmp/v/$2/job.json
python3 - "$2" <<'P'
import json,subprocess,sys
from PIL import Image
import io
i=sys.argv[1];S=json.load(open(f'/tmp/v/{i}/job.json'))['scenes'];im=[]
for s in S:
    for k in (0.12,0.5,0.92):
        b=subprocess.run(['ffmpeg','-v','error','-ss',str(s['start']+s['duration']*k),'-i',f'/tmp/out/{i}.mp4','-frames:v','1','-vf','scale=216:384','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout; im.append(Image.open(io.BytesIO(b)).convert('RGB'))
c=9;w=Image.new('RGB',(216*c,384*((len(im)+c-1)//c)));[w.paste(a,(216*(n%c),384*(n//c))) for n,a in enumerate(im)];w.save(f'/tmp/out/{i}.jpg',quality=86)
P

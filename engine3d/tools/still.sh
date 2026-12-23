# still.sh <id> "esc:cuadro esc:cuadro ..." salida.jpg [size] [samples]   (job en /tmp/v/<id>/job.json)
D=$(cd "$(dirname "$0")/.." && pwd); rm -rf /tmp/st; mkdir -p /tmp/st
for q in $2; do python3 $D/render3d.py /tmp/v/$1/job.json /tmp/st ${q%%:*} --only ${q##*:} --size ${4:-360x640} --samples ${5:-10} 2>&1 | grep -E "rror|line"; done
python3 -c "
from PIL import Image;import glob
f=sorted(glob.glob('/tmp/st/*.jpg'));im=[Image.open(x).resize((432,768)) for x in f];c=5
w=Image.new('RGB',(432*c,768*((len(im)+c-1)//c)));[w.paste(a,(432*(i%c),768*(i//c))) for i,a in enumerate(im)];w.save('$3',quality=88)"

# sheet.sh сцена:сек ... -> /tmp/sh.jpg
cd /root/quest/show3d; rm -f /tmp/sh_*.jpg; i=0; for a in "$@"; do i=$((i+1)); echo "python3 still.py ${a%%:*} ${a##*:} ${W:-300} ${HH:-400} ${S:-6} /tmp/sh_$(printf %02d $i).jpg 2>&1 | grep -i 'error' "; done | xargs -P 4 -I{} sh -c "{}"
montage /tmp/sh_*.jpg -tile ${C:-6}x -geometry +2+2 -background black /tmp/sh.jpg 2>/dev/null || python3 - <<'P'
from PIL import Image; import glob
f=sorted(glob.glob('/tmp/sh_*.jpg')); m=[Image.open(x) for x in f]; w,h=m[0].size; C=6; W=Image.new('RGB',(w*min(C,len(m)),h*((len(m)+C-1)//C)))
for i,x in enumerate(m): W.paste(x,((i%C)*w,(i//C)*h))
W.save('/tmp/sh.jpg')
P

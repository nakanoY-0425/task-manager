f=$1; o=$2; shift 2; rm -rf s_$o; mkdir s_$o; i=0
for t in "$@"; do i=$((i+1)); ffmpeg -nostdin -v error -y -ss $t -i $f -frames:v 1 -vf scale=300:-1 s_$o/$(printf %02d $i).png; done
python3 -c "
from PIL import Image
import glob
F=sorted(glob.glob('s_$o/*.png'));o=Image.new('RGB',(300*6,533*((len(F)+5)//6)))
for n,f in enumerate(F): o.paste(Image.open(f).convert('RGB'),(300*(n%6),533*(n//6)))
o.save('$o.jpg',quality=88)"

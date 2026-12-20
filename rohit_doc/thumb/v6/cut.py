import sys
from rembg import remove,new_session
from PIL import Image
n,f,model=sys.argv[1:4]; box=tuple(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 else None
im=Image.open(f).convert('RGB')
if box: im=im.crop(box)
o=remove(im,session=new_session(model)); o.save(f'cut_{n}.png'); print(n,o.size,o.getbbox())

# usage: python3 -I shots.py <outdir> <src>=<name> ...  -> writes name.jpg (max 1600) + name-t.jpg (max 520), prints json sizes
import sys, os, json
from PIL import Image
out=sys.argv[1]; os.makedirs(out, exist_ok=True)
res={}
for arg in sys.argv[2:]:
    src,name=arg.rsplit('=',1)
    im=Image.open(src); im=im.convert('RGB')
    big=im.copy(); big.thumbnail((1600,1600), Image.LANCZOS)
    big.save(os.path.join(out,name+'.jpg'),quality=82,optimize=True,progressive=True)
    t=im.copy(); t.thumbnail((640,640), Image.LANCZOS)
    t.save(os.path.join(out,name+'-t.jpg'),quality=76,optimize=True,progressive=True)
    res[name]={'w':big.width,'h':big.height,'tw':t.width,'th':t.height,'kb':os.path.getsize(os.path.join(out,name+'.jpg'))//1024}
print(json.dumps(res))

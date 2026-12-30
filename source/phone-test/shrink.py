import glob,os
from PIL import Image
for f in glob.glob('*.png'):
    i=Image.open(f).convert('RGB');i.resize((540,i.height*540//i.width)).save(f[:-4]+'.jpg',quality=86);os.remove(f)

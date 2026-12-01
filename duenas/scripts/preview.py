# preview.py module times... : composites seg frame + overlay at given timeline times into a contact sheet
import sys, importlib, subprocess, numpy as np
from PIL import Image
import engine
mod = importlib.import_module(sys.argv[1]); e = mod.E; name = sys.argv[2]
ts = [float(x) for x in sys.argv[3].split(',')]
L = mod.layers(e); tiles = []
for t in ts:
    seg = [g for g in e.segs if e.tl[g['id']][0] <= t < e.tl[g['id']][1]][-1]
    lt = t - e.tl[seg['id']][0]
    raw = subprocess.run(['ffmpeg','-v','error','-ss',f'{lt:.3f}','-i',f"{engine.P('work',name,'seg',seg['id']+'.mp4')}",'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    base = Image.fromarray(np.frombuffer(raw,np.uint8).reshape(1920,1080,3)).convert('RGBA')
    base.alpha_composite(Image.fromarray(engine.composite(L,t),'RGBA'))
    # safe-zone guides
    from PIL import ImageDraw; d=ImageDraw.Draw(base)
    d.rectangle((60,220,1080-140,1920-380),outline=(0,255,0,255),width=3)
    d.text((20,20),f'{t:.1f}s {seg["id"]}',fill=(255,255,0,255),font=engine.czb(60))
    tiles.append(base.convert('RGB').resize((360,640)))
cols=min(6,len(tiles)); rows=(len(tiles)+cols-1)//cols
sheet=Image.new('RGB',(360*cols,640*rows))
for i,tl in enumerate(tiles): sheet.paste(tl,((i%cols)*360,(i//cols)*640))
sheet.save(engine.P('work',name,'preview.jpg'),quality=85); print('ok')

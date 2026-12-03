import subprocess, io, sys
sys.path.insert(0,'scripts')
from edl import SEGS
from PIL import Image, ImageDraw
w=180; tiles=[]
def grab(path,t):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',path,'-frames:v','1','-vf',f'scale={w}:320','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
    return Image.open(io.BytesIO(r)).convert('RGB')
for s in SEGS:
    print(s["id"],flush=True); t=s["dur"]/2; sp=s.get('speed',1)
    a=grab(f"raw/{s['src']}.mov", s['ss']+(0 if s.get('freeze') else t*sp)); b=grab(f"seg/{s['id']}.mp4",t)
    c=Image.new('RGB',(w*2,320)); c.paste(a,(0,0)); c.paste(b,(w,0)); ImageDraw.Draw(c).text((4,4),s['id'],fill='yellow'); tiles.append(c)
cols=5
o=Image.new('RGB',(cols*(w*2+6),((len(tiles)+cols-1)//cols)*326),'white')
for i,t in enumerate(tiles): o.paste(t,((i%cols)*(w*2+6),(i//cols)*326))
o.save('st/grade_cmp.jpg',quality=88)

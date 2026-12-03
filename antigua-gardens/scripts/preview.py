import sys, subprocess, io
sys.path.insert(0, 'scripts')
from edl import SEGS, timeline
import overlay
from PIL import Image
tl, T = timeline()
ts = [float(x) for x in sys.argv[1:]]
outs = []
for t in ts:
    s = [s for s in SEGS if tl[s['id']][0] <= t < tl[s['id']][1]][-1]
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t - tl[s['id']][0]), '-i', f"seg/{s['id']}.mp4", '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    b = Image.open(io.BytesIO(r)).convert('RGBA'); b.alpha_composite(Image.fromarray(overlay.frame(t), 'RGBA'))
    outs.append(b.convert('RGB').resize((360, 640)))
c = Image.new('RGB', (360 * len(outs), 640))
for i, o in enumerate(outs): c.paste(o, (i * 360, 0))
c.save('st/preview.jpg', quality=88)

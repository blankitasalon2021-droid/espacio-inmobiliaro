# Frame compositor: graded segments + transitions + Ken Burns + animated layers -> video-only MP4.
# usage: python3 compose.py v1|v2|v3 [--preview t1,t2,...]
import subprocess, numpy as np, cv2, sys, os, json, math
from edl import SEGS, FPS, W, H, HND, TOTAL, WORK, TL
import gfx, versions

class SegReader:
    def __init__(self, sid):
        self.path = f'{WORK}/seg/{sid}.mp4'; self.p = None; self.k = -1; self.cur = None
    def get(self, k):
        if self.p is None or k < self.k:
            if self.p: self.p.kill()
            self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', self.path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                      stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
            self.k = -1
        while self.k < k:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            self.cur = np.frombuffer(buf, np.uint8).reshape(H, W, 3); self.k += 1
        return self.cur
    def close(self):
        if self.p: self.p.kill(); self.p = None

def zoom(img, z, cx=0.5, cy=0.5):
    if abs(z - 1) < 1e-4: return img
    w, h = W / z, H / z
    x0 = (W - w) * cx; y0 = (H - h) * cy
    M = np.array([[z, 0, -x0 * z], [0, z, -y0 * z]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def radial_blur(img, strength, n=6):
    if strength < 0.01: return img
    acc = img.astype(np.float32).copy()
    for i in range(1, n):
        acc += zoom(img, 1 + 0.035 * strength * i).astype(np.float32)
    return acc / n

class Seg:
    def __init__(self, s):
        self.s = s; self.r = SegReader(s['id'])
    def frame(self, t, cfg):
        s = self.s
        k = int(round((t - s['t0'] + HND) * FPS))
        k = max(0, min(k, round((s['dur'] + 2 * HND) * FPS) - 1))
        img = self.r.get(k).astype(np.float32) / 255
        z0, z1 = cfg['kb'].get(s['id'], (1, 1))
        p = (t - s['t0']) / s['dur']
        img = zoom(img, z0 + (z1 - z0) * min(max(p, -0.2), 1.2))
        fx = cfg.get('bgfx', {}).get(s['id'])
        if fx: img = fx(img, t)
        return img

def build_person_masker():
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    opt = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=versions.SEG_MODEL), output_confidence_masks=True)
    seg = vision.ImageSegmenter.create_from_options(opt)
    state = {'prev': None}
    def mask(img):
        rgb = (np.clip(img, 0, 1) * 255).astype(np.uint8)
        r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
        m = 1 - r.confidence_masks[0].numpy_view()[..., 0] if r.confidence_masks[0].numpy_view().ndim == 3 else 1 - r.confidence_masks[0].numpy_view()
        m = cv2.GaussianBlur(np.clip((m - 0.35) / 0.3, 0, 1).astype(np.float32), (0, 0), 2.0)
        if state['prev'] is not None: m = 0.55 * m + 0.45 * state['prev']
        state['prev'] = m
        return m[..., None]
    return mask

def transition(kind, A, B, p, dirn=1):
    e = gfx.ease_io(p)
    if kind == 'fade':
        return A * (1 - e) + B * e
    if kind == 'whip':
        off = int(e * W) * dirn
        out = np.empty_like(A)
        M1 = np.float32([[1, 0, -off], [0, 1, 0]]); M2 = np.float32([[1, 0, W * dirn - off], [0, 1, 0]])
        a = cv2.warpAffine(A, M1, (W, H), borderMode=cv2.BORDER_CONSTANT)
        b = cv2.warpAffine(B, M2, (W, H), borderMode=cv2.BORDER_CONSTANT)
        maskb = np.zeros((H, W, 1), np.float32)
        if dirn > 0: maskb[:, max(0, W - off):] = 1
        else: maskb[:, :min(W, -off)] = 1
        out = a * (1 - maskb) + b * maskb
        k = int(1 + 220 * math.sin(math.pi * p))
        return cv2.blur(out, (k, 1)) if k > 2 else out
    if kind == 'zoom':
        if p < 0.5:
            q = p / 0.5; return radial_blur(zoom(A, 1 + 0.45 * q * q), q)
        q = (1 - p) / 0.5; return radial_blur(zoom(B, 1 + 0.35 * q * q), q)
    if kind == 'flash':
        base = A if p < 0.5 else B
        wv = (1 - abs(p - 0.5) * 2) ** 1.4
        return base * (1 - wv) + wv
    return B if p >= 0.5 else A

def main():
    ver = sys.argv[1]
    preview = None
    if '--preview' in sys.argv:
        preview = [float(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')]
    cfg = versions.build(ver)
    layers = cfg['layers']
    segs = [Seg(s) for s in SEGS]
    masker = build_person_masker() if cfg.get('mask_segs') else None
    # events for the sound designer
    ev = []
    for ly in layers:
        if getattr(ly, 'sfx', None): ev.append((round(ly.t0, 3), ly.sfx))
    for i in range(1, len(SEGS)):
        kind, d = cfg['trans'].get(SEGS[i]['id'], ('cut', 0))
        if kind != 'cut': ev.append((round(SEGS[i]['t0'], 3), 'tr_' + kind))
    json.dump(sorted(ev), open(f'{WORK}/events_{ver}.json', 'w'))
    os.makedirs(f'{WORK}/out', exist_ok=True)

    def render(t):
        idx = next(i for i, s in enumerate(SEGS) if s['t0'] <= t < s['t1'] or i == len(SEGS) - 1)
        img = None
        for j in (idx, idx + 1):            # transition around cut at SEGS[j].t0
            if j <= 0 or j >= len(SEGS): continue
            kind, d = cfg['trans'].get(SEGS[j]['id'], ('cut', 0))
            c = SEGS[j]['t0']
            if kind != 'cut' and c - d / 2 <= t < c + d / 2:
                p = (t - (c - d / 2)) / d
                A = segs[j - 1].frame(t, cfg); B = segs[j].frame(t, cfg)
                img = transition(kind, A, B, p, cfg.get('whipdir', {}).get(SEGS[j]['id'], 1))
                break
        if img is None:
            img = segs[idx].frame(t, cfg)
        cur = SEGS[idx]['id']
        if masker and cur in cfg['mask_segs']:
            m = masker(img); person = img.copy()
            gfx.composite(img, layers, t, behind=True)
            img = img * (1 - m) + person * m
        else:
            gfx.composite(img, layers, t, behind=True)
        gfx.composite(img, layers, t, behind=False)
        return img

    if preview:
        for t in preview:
            for s in segs: s.r.close()
            img = render(t)
            cv2.imwrite(f'{WORK}/out/pv_{ver}_{t:05.2f}.jpg', cv2.cvtColor((np.clip(img, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
        print('preview ok'); return

    NF = round(TOTAL * FPS)
    out = f'{WORK}/out/{ver}_video.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                          '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], stdin=subprocess.PIPE)
    for n in range(NF):
        t = n / FPS
        for sg in segs:                      # free readers of segments already played
            if sg.s['t1'] + HND < t: sg.r.close()
        img = render(t)
        if t > TOTAL - 0.35: img = img * max(0, (TOTAL - t) / 0.35)
        p.stdin.write((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
        if n % 300 == 0: print(ver, 'frame', n, '/', NF, flush=True)
    p.stdin.close(); p.wait()
    print('done', out)

if __name__ == '__main__':
    main()

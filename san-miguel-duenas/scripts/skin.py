# Lightens only Dani's skin (face, neck, hands) in a rendered segment.
# Skin is found with MediaPipe's multiclass selfie segmenter (models/selfie_multiclass_256x256.tflite):
# Dani is tracked from a seed box per shot; each frame a crop around him gives body-skin + face-skin,
# gated by skin chroma (so white walls never count), smoothed in time, then a soft luma lift is blended in.
import numpy as np, subprocess, os, sys, cv2
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
HERE = os.path.dirname(os.path.realpath(__file__))
MODEL = os.path.join(HERE, '..', 'models', 'selfie_multiclass_256x256.tflite')
import threading
_tls = threading.local()   # one segmenter per thread (render_segments runs shots in parallel)
def _seg():
    if not hasattr(_tls, 'seg'):
        _tls.seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=BaseOptions(model_asset_path=MODEL), output_confidence_masks=True))
    return _tls.seg
W, H = 1080, 1920
# Where Dani stands in the first frame of each of his shots in the final cut (x, y, w, h at 1080x1920).
SEEDS = {'a': (480, 880, 160, 340), 'd': (380, 860, 120, 320), 'e': (470, 840, 140, 360), 'i': (420, 800, 140, 400),
         'l': (420, 780, 320, 780), 't': (580, 860, 140, 260), 'y': (440, 580, 140, 300)}

def _run(rgb):
    r = _seg().segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
    return [np.squeeze(m.numpy_view()) for m in r.confidence_masks]   # 0 bg,1 hair,2 body-skin,3 face-skin,4 clothes,5 other

def _resized(cm, w, h):
    return cv2.resize(cm.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)

def track(rgb, box):
    """One frame: segment a square crop around the previous box; return (skin mask, updated box)."""
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2; s = max(w, h) * 1.35 + 80
    bx0, by0 = int(max(0, cx - s / 2)), int(max(0, cy - s / 2))
    bx1, by1 = int(min(W, cx + s / 2)), int(min(H, cy + s / 2))
    cw, ch = bx1 - bx0, by1 - by0
    cm = _run(rgb[by0:by1, bx0:bx1])
    person = _resized(1 - cm[0], cw, ch)
    sk = _resized(np.clip(cm[2] + cm[3], 0, 1), cw, ch)
    n, lab, st, _ = cv2.connectedComponentsWithStats((person > 0.5).astype(np.uint8))
    m = np.zeros((H, W), np.float32)
    if n >= 2:   # keep the blob nearest the previous centre: that is Dani
        c = np.array([cx - bx0, cy - by0])
        cents = st[1:, :2] + st[1:, 2:4] / 2
        i = 1 + int(np.argmin(((cents - c) ** 2).sum(1) / np.maximum(st[1:, cv2.CC_STAT_AREA], 1) ** 0.3))
        keep = cv2.dilate((lab == i).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
        m[by0:by1, bx0:bx1] = sk * keep
        nx, ny, nw, nh = st[i, :4]
        nb = np.array([bx0 + nx, by0 + ny, nw, nh], float)
        box = tuple(0.6 * nb + 0.4 * np.array(box, float))
    x_ = rgb.astype(np.float32)   # chroma gate: real skin is warm (Cr well above Cb); walls/shirt are neutral
    cb = 128 - .168736 * x_[..., 0] - .331264 * x_[..., 1] + .5 * x_[..., 2]
    cr = 128 + .5 * x_[..., 0] - .418688 * x_[..., 1] - .081312 * x_[..., 2]
    return m * np.clip((cr - cb - 8) / 12, 0, 1), box

def lift(rgb, m, amount=0.22):
    x = rgb.astype(np.float32) / 255
    up = 1 - (1 - x) ** (1 + amount * 2.2)          # brighten mids, keep highlights from clipping
    g = up.mean(2, keepdims=True); up = g + (up - g) * 0.94   # a touch less orange
    mm = cv2.GaussianBlur(m, (0, 0), 2.5)[..., None]
    return np.clip((x * (1 - mm) + up * mm) * 255 + 0.5, 0, 255).astype(np.uint8)

def process(src, dst, seed, fps=30, preview=None):
    raw = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps),
                            '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', dst], stdin=subprocess.PIPE)
    prev = None; box = seed; k = 0
    while True:
        b = raw.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        m, box = track(f, box)
        if preview and k == 15: cv2.imwrite(preview, (m * 255).astype(np.uint8))
        prev = m if prev is None else 0.55 * m + 0.45 * prev  # temporal smoothing: no flicker
        enc.stdin.write(lift(f, prev).tobytes()); k += 1
    enc.stdin.close(); enc.wait(); raw.wait()
    return k

if __name__ == '__main__':
    print(process(sys.argv[1], sys.argv[2], tuple(map(float, sys.argv[3].split(',')))))

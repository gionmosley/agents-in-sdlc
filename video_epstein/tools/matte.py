#!/usr/bin/env python3
"""Person mattes for the host frames: footage/mattes/m_%05d.png (1920x1080, LA, alpha = person).

A person model (u2net_human_seg) gives the body region and the interior (white tank top);
a luminance/chroma key against the white cyclorama gives crisp edges on hair and the dark suit.
Usage: matte.py WORKERS [WORKER_INDEX]   (host frame ranges come from footage/edl.json)
"""
import json, os, sys
import numpy as np
from PIL import Image
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FR, OUT = os.path.join(ROOT, 'footage/frames'), os.path.join(ROOT, 'footage/mattes')
FPS = 30


def host_frames():
    edl = json.load(open(os.path.join(ROOT, 'footage/edl.json')))['edl']
    total = json.load(open(os.path.join(ROOT, 'timeline.json')))['total']
    fs = set()
    for k, e in enumerate(edl):
        if 'hseg' not in (e[3] if len(e) > 3 else {}):
            continue
        a = e[0]; b = edl[k + 1][0] if k + 1 < len(edl) else total
        fs.update(range(max(0, round(a * FPS) - 3), round(b * FPS) + 3))
    return sorted(fs)


def matte(img, sess):
    from rembg import remove
    rgb = np.asarray(img.convert('RGB').resize((1920, 1080), Image.LANCZOS))
    seg = np.asarray(remove(Image.fromarray(rgb), session=sess, only_mask=True).convert('L'), np.float32) / 255
    body = (seg > .5).astype(np.uint8)
    region = cv2.dilate(body, np.ones((41, 41), np.uint8))            # where an edge may be
    core = cv2.erode(body, np.ones((25, 25), np.uint8)).astype(np.float32)
    core = cv2.GaussianBlur(core, (0, 0), 4)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
    L, S = hsv[..., 2], hsv[..., 1] / 255
    # background brightness/saturation outside the region, filled in by normalised blur
    w = (1 - region).astype(np.float32)
    def fill(v):
        num = cv2.GaussianBlur(v * w, (0, 0), 45); den = cv2.GaussianBlur(w, (0, 0), 45)
        return num / np.maximum(den, 1e-4)
    bgL, bgS = fill(L), fill(S)
    key = np.maximum(np.clip((bgL - L - 10) / 34, 0, 1), np.clip((S - bgS - .07) / .12, 0, 1))
    a = np.maximum(core, key) * region
    a = np.maximum(a, seg * cv2.erode(body, np.ones((9, 9), np.uint8)))  # model's own soft interior
    # holes (e.g. the white tank top) = background not reachable from the top or side edges
    bg = (a < .5).astype(np.uint8)
    n, lab = cv2.connectedComponents(bg, connectivity=4)
    edge = set(np.unique(np.concatenate([lab[0], lab[:, 0], lab[:, -1]]))) - {0}
    hole = (bg == 1) & ~np.isin(lab, list(edge))
    a[hole] = 1
    solid = ((a >= .5) | hole).astype(np.uint8)
    a = np.maximum(a, cv2.erode(solid, np.ones((7, 7), np.uint8)).astype(np.float32))
    a = cv2.GaussianBlur(a, (0, 0), .8)
    return (np.clip(a, 0, 1) * 255).astype(np.uint8)


def main():
    nw = int(sys.argv[1]); wi = int(sys.argv[2]) if len(sys.argv) > 2 else None
    fs = host_frames()
    if wi is None:
        print(len(fs), 'host frames'); return
    os.makedirs(OUT, exist_ok=True)
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    from rembg import new_session
    sess = new_session('u2net_human_seg')
    mine = fs[wi::nw]
    for n, f in enumerate(mine):
        o = os.path.join(OUT, f'm_{f:05d}.png')
        if os.path.exists(o):
            continue
        a = matte(Image.open(os.path.join(FR, f'f_{f:05d}.jpg')), sess)
        la = np.dstack([np.zeros_like(a), a])
        Image.fromarray(la, 'LA').save(o + '.tmp.png', optimize=False); os.replace(o + '.tmp.png', o)
        if n % 50 == 0:
            print(wi, n, len(mine), flush=True)


if __name__ == '__main__':
    main()

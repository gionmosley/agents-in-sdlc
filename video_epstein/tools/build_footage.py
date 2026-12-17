#!/usr/bin/env python3
"""Build the footage layer as JPEG frames (footage/frames/f_00000.jpg ...) from footage/edl.json.

EDL entry: [t0, src, sin, opts]
  src   path relative to the project root, or "black"
  sin   source in-point in seconds (ignored for host entries with "hseg")
  opts  dim    brightness multiplier (news default .62)
        g      grade: news | host | cold
        crop   [x, y, w, h] fractions of the source frame
        pan    slow horizontal drift (default on for news, off for host)
        res    output height 1080 or 2160 (host default 2160)
        hseg   host segment id: in-point follows the timeline so lips stay in sync
        spd    playback speed of the source (e.g. .8 for a gentle slow-down)
        fi     fade in from black (seconds)
        cr     on-screen source credit
Also writes stage/footcredits.js.
usage: python3 tools/build_footage.py [jobs] [only_index ...]"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
E = json.load(open(os.path.join(ROOT, 'footage/edl.json')))
TL = json.load(open(os.path.join(ROOT, 'timeline.json')))
SEGS = {s['id']: s for s in TL['segs']}
edl, total = E['edl'], TL['total']
OUT = os.path.join(ROOT, 'footage/frames'); os.makedirs(OUT, exist_ok=True)

GRADES = {
    'news': "eq=contrast=1.12:saturation=0.72:gamma=0.94,colorbalance=rs=0.05:bs=-0.05:rm=0.035:bm=-0.035:rh=0.02:bh=-0.04",
    'cold': "eq=contrast=1.15:saturation=0.35:gamma=0.92,colorbalance=rs=-0.03:bs=0.05:rm=-0.02:bm=0.04",
    'host': "eq=contrast=1.03:saturation=0.96",
}

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode().strip())

def job(i):
    t0, src, sin, o = edl[i]
    t1 = edl[i + 1][0] if i + 1 < len(edl) else total
    f0, f1 = round(t0 * FPS), round(t1 * FPS)
    n = f1 - f0; d = n / FPS
    host = 'hseg' in o
    H = o.get('res', 2160 if host else 1080); W = H * 16 // 9
    if src == 'black':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x050505:s={W}x{H}:r={FPS}',
               '-frames:v', str(n), '-start_number', str(f0), '-q:v', '3', os.path.join(OUT, 'f_%05d.jpg')]
        subprocess.run(cmd, capture_output=True)
        return f"{i:02d} {t0:7.2f} black d={d:5.2f}"
    path = os.path.join(ROOT, src)
    sd = dur(path)
    if host:
        seg = SEGS[o['hseg']]
        sin = seg['src_in'] + (f0 / FPS - seg['t0'])
    slow = 1.0 / o['spd'] if 'spd' in o else 1.0   # spd < 1 plays the source slower
    if sin + d / slow > sd - 0.05:
        if host:
            sin = max(0.0, sd - d - 0.05)
        else:
            sin = max(0.0, sd - d - 0.1)
            if sin + d > sd - 0.1:
                slow = (d + 0.2) / max(sd - 0.2, 0.5); sin = 0.0
    grade = GRADES[o.get('g', 'host' if host else 'news')]
    dim = o.get('dim', 1.0 if host else 0.62)
    pre = (f"setpts=PTS*{slow:.4f}," if slow > 1 else "") + f"fps={FPS},"
    if 'crop' in o:
        x, y, w, h = o['crop']
        pre += f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},"
    pan = o.get('pan', not host)
    if pan:
        dirn = 1 if i % 2 == 0 else -1
        xexpr = f"(iw-ow)*({0 if dirn > 0 else 1}+{dirn}*t/{d:.3f})"
        W2, H2 = round(W * 1.05 / 2) * 2, round(H * 1.05 / 2) * 2
        geo = (f"scale={W2}:{H2}:force_original_aspect_ratio=increase:flags=lanczos,crop={W2}:{H2},"
               f"crop={W}:{H}:x='{xexpr}':y=(ih-oh)/2")
    else:
        geo = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    fc = f"[0:v]{pre}{geo},{grade}"
    if dim < 0.999:
        fc += f",colorlevels=romax={dim:.3f}:gomax={dim:.3f}:bomax={dim:.3f}"
    if o.get('fi'):
        fc += f",fade=in:st=0:d={o['fi']}"
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{sin:.3f}', '-i', path, '-filter_complex', fc,
           '-frames:v', str(n), '-start_number', str(f0), '-q:v', '3', os.path.join(OUT, 'f_%05d.jpg')]
    r = subprocess.run(cmd, capture_output=True, text=True)
    made = sum(1 for k in range(f0, f1) if os.path.exists(os.path.join(OUT, f'f_{k:05d}.jpg')))
    status = 'ok' if made == n else f'MISSING {n - made}/{n}'
    return f"{i:02d} {t0:7.2f} {os.path.basename(src):26s} in={sin:6.2f} d={d:5.2f} {W}x{H} {status} {r.stderr.strip()[:300]}"

if __name__ == '__main__':
    jobs = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    only = [int(x) for x in sys.argv[2:]]
    idx = only or list(range(len(edl)))
    with ThreadPoolExecutor(jobs) as ex:
        for line in ex.map(job, idx):
            print(line, flush=True)
    cr = []
    for i, (t0, src, sin, o) in enumerate(edl):
        t1 = edl[i + 1][0] if i + 1 < len(edl) else total
        if o.get('cr'): cr.append([t0, t1, o['cr']])
    with open(os.path.join(ROOT, 'stage/footcredits.js'), 'w') as f:
        f.write('window.FOOTCREDITS = ' + json.dumps(cr) + ';\n')

#!/usr/bin/env python3
"""Build the graded footage layer as JPEG frames (footage/frames/f_00000.jpg ...) from footage/edl.json.
Also writes stage/footcredits.js with on-screen source credits.
usage: python3 build_footage.py [jobs] [only_index ...]"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
FPS = 30
E = json.load(open(os.path.join(ROOT, 'footage/edl.json')))
edl, total = E['edl'], E['total']
OUT = os.path.join(ROOT, 'footage/frames'); os.makedirs(OUT, exist_ok=True)

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode().strip())

GRADE = ("eq=contrast=1.12:saturation=0.72:gamma=0.94,"
         "colorbalance=rs=0.05:bs=-0.05:rm=0.035:bm=-0.035:rh=0.02:bh=-0.04")

def job(i):
    t0, src, sin, o = edl[i]
    t1 = edl[i + 1][0] if i + 1 < len(edl) else total
    f0, f1 = round(t0 * FPS), round(t1 * FPS)
    n = f1 - f0; d = n / FPS
    path = os.path.join(ROOT, 'footage', src)
    sd = dur(path)
    slow = 1.0
    if sin + d > sd - 0.1:
        sin = max(0.0, sd - d - 0.1)
        if sin + d > sd - 0.1:
            slow = (d + 0.2) / max(sd - 0.2, 0.5)
            sin = 0.0
    dim = o.get('dim', 0.6)
    pre = f"setpts=PTS*{slow:.4f}," if slow > 1 else ""
    pre += "fps=30,"
    if 'crop' in o:
        x, y, w, h = o['crop']
        pre += f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},"
    dirn = 1 if i % 2 == 0 else -1
    xexpr = f"(iw-ow)*({0 if dirn > 0 else 1}+{dirn}*t/{d:.3f})"
    if 'v' in o:
        px = o['v']
        fc = (f"[0:v]{pre}split[a][b];"
              f"[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,gblur=sigma=40,colorlevels=romax={dim*0.45:.3f}:gomax={dim*0.45:.3f}:bomax={dim*0.45:.3f}[bg];"
              f"[b]scale=-2:790,{GRADE},colorlevels=romax={min(1,dim+0.1):.3f}:gomax={min(1,dim+0.1):.3f}:bomax={min(1,dim+0.1):.3f}[fg];"
              f"[bg][fg]overlay=x=(W-w)/2+({px}):y=(H-h)/2,{GRADE}")
    else:
        fc = (f"[0:v]{pre}scale=2016:1134:force_original_aspect_ratio=increase:flags=lanczos,crop=2016:1134,"
              f"crop=1920:1080:x='{xexpr}':y=(ih-oh)/2,{GRADE},"
              f"colorlevels=romax={dim:.3f}:gomax={dim:.3f}:bomax={dim:.3f}")
    if o.get('fi'):
        fc += f",fade=in:st=0:d={o['fi']}"
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{sin:.3f}', '-i', path, '-filter_complex', fc,
           '-frames:v', str(n), '-start_number', str(f0), '-q:v', '3', os.path.join(OUT, 'f_%05d.jpg')]
    r = subprocess.run(cmd, capture_output=True, text=True)
    made = sum(1 for k in range(f0, f1) if os.path.exists(os.path.join(OUT, f'f_{k:05d}.jpg')))
    status = 'ok' if made == n else f'MISSING {n - made}/{n}'
    return f"{i:02d} {t0:7.2f} {src:32s} in={sin:6.2f} d={d:5.2f} slow={slow:.2f} {status} {r.stderr.strip()[:200]}"

if __name__ == '__main__':
    jobs = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    only = [int(x) for x in sys.argv[2:]]
    idx = only or list(range(len(edl)))
    with ThreadPoolExecutor(jobs) as ex:
        for line in ex.map(job, idx):
            print(line, flush=True)
    # credits
    cr = []
    for i, (t0, src, sin, o) in enumerate(edl):
        t1 = edl[i + 1][0] if i + 1 < len(edl) else total
        if o.get('cr'): cr.append([t0, t1, o['cr']])
    with open(os.path.join(ROOT, 'stage/footcredits.js'), 'w') as f:
        f.write('window.FOOTCREDITS = ' + json.dumps(cr) + ';\n')

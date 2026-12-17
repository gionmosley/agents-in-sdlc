#!/usr/bin/env python3
"""Tighten narration: cap long pauses (using whisper word times) and speed up slightly.
Writes audio/narr/tN/sXX.wav (48 kHz mono) and audio/narr/words_tight.json."""
import json, os, subprocess, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = os.path.join(ROOT, 'audio/narr')
CAP = float(os.environ.get('CAP', .55))
TEMPO = float(os.environ.get('TEMPO', 1.04))
SR = 48000
W = json.load(open(os.path.join(N, 'words.json')))
OUT = os.path.join(N, 'tight'); os.makedirs(OUT, exist_ok=True)
res = {}
for sec, ws in W.items():
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', os.path.join(N, sec + '.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'])
    a = np.frombuffer(raw, np.float32).copy()
    cuts = []  # (start, end) seconds removed
    for p, q in zip(ws, ws[1:]):
        g = q[0] - p[1]
        if g > CAP:
            cuts.append((p[1] + CAP / 2, q[0] - CAP / 2))
    # trailing silence: keep .35 s after the last word
    endk = min(len(a) / SR, ws[-1][1] + .35)
    keep, t = [], 0.0
    for c0, c1 in cuts:
        keep.append((t, c0)); t = c1
    keep.append((t, endk))
    xf = int(.012 * SR)
    pieces = []
    for k0, k1 in keep:
        seg = a[int(k0 * SR):int(k1 * SR)].copy()
        if len(seg) > 2 * xf:
            ramp = .5 - .5 * np.cos(np.linspace(0, np.pi, xf))
            seg[:xf] *= ramp; seg[-xf:] *= ramp[::-1]
        pieces.append(seg)
    b = np.concatenate(pieces)
    tmp = os.path.join(OUT, sec + '_cut.f32'); b.astype(np.float32).tofile(tmp)
    wav = os.path.join(OUT, sec + '.wav')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', tmp,
                           '-af', f'atempo={TEMPO}', '-c:a', 'pcm_s16le', '-ar', str(SR), wav])
    os.remove(tmp)
    def mp(x):
        rem = 0.0
        for c0, c1 in cuts:
            if x >= c1: rem += c1 - c0
            elif x > c0: rem += x - c0
        return (x - rem) / TEMPO
    nw = [[round(mp(s), 3), round(mp(e), 3), w] for s, e, w in ws]
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav]))
    res[sec] = {'dur': round(d, 3), 'words': nw}
    print(sec, 'orig', round(len(a) / SR, 2), 'cuts', len(cuts), 'removed', round(sum(c1 - c0 for c0, c1 in cuts), 2), '->', round(d, 2))
json.dump(res, open(os.path.join(N, 'words_tight.json'), 'w'))
print('total', round(sum(v['dur'] for v in res.values()), 2))

#!/usr/bin/env python3
"""Lay out narration sections and host segments on one timeline.
Writes timeline.json: {total, segs:[{id,kind,t0,t1,src_in,src_out}], words:[[t0,t1,word,seg]]}"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NW = json.load(open(os.path.join(ROOT, 'audio/narr/words_tight.json')))
HW = json.load(open(os.path.join(ROOT, 'host/host_words.json')))
HB = json.load(open(os.path.join(ROOT, 'host/speech_bounds.json')))
CLIPDUR = {'h1': 15.02, 'h2': 14.02, 'h3': 16.02, 'h4': 14.02}
ORDER = ['s01', 'h1', 's03', 's04', 'h2', 's06', 's07', 'h3', 's09', 's10', 'h4']
GAP = {('n', 'h'): .30, ('h', 'n'): .25, ('n', 'n'): .35}
END_CARD = 6.0
t = .15
segs, words, prev = [], [], None
for sid in ORDER:
    kind = 'h' if sid[0] == 'h' else 'n'
    if prev: t += GAP[(prev, kind)]
    if kind == 'n':
        d = NW[sid]['dur']
        segs.append({'id': sid, 'kind': 'narr', 't0': round(t, 3), 't1': round(t + d, 3)})
        for s, e, w in NW[sid]['words']: words.append([round(t + s, 3), round(t + e, 3), w, sid])
    else:
        on, off = HB[sid]
        si, so = max(0, on - .30), min(CLIPDUR[sid], off + .35)
        d = so - si
        segs.append({'id': sid, 'kind': 'host', 't0': round(t, 3), 't1': round(t + d, 3), 'src_in': round(si, 3), 'src_out': round(so, 3)})
        hw = HW[sid]
        hw[0][0] = on  # whisper puts the first word at 0.0
        for s, e, w in hw: words.append([round(t + s - si, 3), round(t + e - si, 3), w, sid])
    t += d; prev = kind
segs.append({'id': 'end', 'kind': 'end', 't0': round(t, 3), 't1': round(t + END_CARD, 3)})
total = round(t + END_CARD, 3)
json.dump({'total': total, 'segs': segs, 'words': words}, open(os.path.join(ROOT, 'timeline.json'), 'w'), indent=0)
for s in segs: print(s)
print('TOTAL', total)

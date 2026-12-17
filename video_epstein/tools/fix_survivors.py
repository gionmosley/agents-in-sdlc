#!/usr/bin/env python3
"""Restore the clipped start of "Survivors," in s04 (whisper gave it a zero-length time, so the
pause trim cut into it). Room is taken from the two pauses before it, so every later word keeps its time."""
import numpy as np, subprocess, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
def rd(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.check_output(cmd), np.float32).copy()
T = rd(os.path.join(ROOT, 'audio/narr/tight/s04_orig.wav'))
O = rd(os.path.join(ROOT, 'audio/narr/s04.mp3'), 'atempo=1.04')      # same tempo as the tight take
S = lambda a, t0, t1: a[int(t0 * SR):int(t1 * SR)].copy()
xf = int(.010 * SR); ramp = .5 - .5 * np.cos(np.linspace(0, np.pi, xf))
def fade(x):
    x[:xf] *= ramp; x[-xf:] *= ramp[::-1]; return x
A = fade(S(T, 0, 20.73))                        # ... "each one." + short pause
B = fade(S(T, 21.05, 21.75))                    # "Third," + pause
C = fade(S(T, 21.91, 23.31))                    # "the part with real teeth."
E = fade(S(O, 25.30 / 1.04, 26.12 / 1.04))      # full "Survivors,"
F = fade(S(T, 23.87, len(T) / SR))              # "members of Congress ..." onward, unchanged timing
d = 23.87 - (len(A) + len(B) + len(C) + len(E)) / SR
D = fade(S(T, 20.62, 20.62 + d))                # room tone from a pause
out = np.concatenate([A, B, C, D, E, F])
print('pause before Survivors %.3f s, length %.3f -> %.3f' % (d, len(T) / SR, len(out) / SR))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le',
                os.path.join(ROOT, 'audio/narr/tight/s04.wav')], input=out.astype(np.float32).tobytes(), check=True)

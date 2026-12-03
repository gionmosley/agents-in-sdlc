"""Clean a Seed Audio VO line without clipping words.
Cuts happen only in real silence: speech regions are detected by energy, regions that are garble (no words from the
expected script) are dropped from the start/end, gaps between regions are capped at 0.3s, every splice gets a 12ms fade.
Usage: python3 vo_clean.py in.wav out.wav "expected text"   -> prints transcript + word timings JSON"""
import sys, re, json, subprocess
import numpy as np
from faster_whisper import WhisperModel

SR = 48000
_M = None


def model():
    global _M
    if _M is None: _M = WhisperModel("small.en", compute_type="int8")
    return _M


def load(p, sr=SR):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"],
                                        capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768


def words_of(a):
    a16 = a[::3]
    segs, _ = model().transcribe(a16, word_timestamps=True)
    return [[w.word.strip(), round(float(w.start), 2), round(float(w.end), 2), round(float(w.probability), 2)] for s in segs for w in s.words]


def norm(w): return re.sub(r"[^a-z0-9']", "", w.lower())


def clean(inp, out, text):
    a = load(inp); hop = SR // 100
    f = np.abs(a[: len(a) // hop * hop]).reshape(-1, hop).max(1)
    idx = np.where(f > 0.015)[0]; regs = []
    for i in idx:
        if regs and i - regs[-1][1] <= 18: regs[-1][1] = i
        else: regs.append([i, i])
    regs = [r for r in regs if r[1] - r[0] >= 6]
    nums = "zero one two three four five six seven eight nine ten".split()
    exp = {norm(w) for w in text.split()}
    exp |= {str(nums.index(w)) for w in exp if w in nums} | {nums[int(w)] for w in exp if w.isdigit() and int(w) <= 10}   # only the script's own numbers
    def ok(r):
        s0, e0 = max(0, (r[0] - 6) * hop), min(len(a), (r[1] + 10) * hop)
        ws = words_of(np.concatenate([np.zeros(SR // 5), a[s0:e0], np.zeros(SR // 5)]))
        return any(norm(w[0]) in exp for w in ws)
    while regs and not ok(regs[0]): regs.pop(0)
    while regs and not ok(regs[-1]): regs.pop()
    fade = int(0.012 * SR); out_ = []
    for j, (s, e) in enumerate(regs):
        s0, e0 = max(0, (s - 6) * hop), min(len(a), (e + 10) * hop)
        seg = a[s0:e0].copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
        if out_: out_.append(np.zeros(int(min(max((s - regs[j - 1][1]) / 100 - 0.16, 0.08), 0.3) * SR)))
        out_.append(seg)
    y = np.concatenate([np.zeros(int(0.02 * SR))] + out_ + [np.zeros(int(0.05 * SR))])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", out], input=y.astype(np.float32).tobytes(), check=True)
    return words_of(load(out)), len(y) / SR


if __name__ == "__main__":
    ws, d = clean(sys.argv[1], sys.argv[2], sys.argv[3])
    print(json.dumps({"dur": round(d, 2), "words": ws}))

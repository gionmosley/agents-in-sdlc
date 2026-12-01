"""Sleek captions: 2-3 word chunks on a frosted dark pill, active word highlighted, pop-in.
Word timing estimated from the VO audio (speech span + pauses) weighted by word length."""
import re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fx import font, POPB, ease_out, overshoot

SW, SH = 1080, 1920
CY = 1235            # caption centre (above the meter, clear of YouTube UI)
HL = (255, 214, 64)  # active word


def speech_segments(path, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.abs(np.frombuffer(raw, np.int16).astype(np.float32))
    hop = int(0.01 * sr); e = np.array([a[i:i + hop].mean() for i in range(0, len(a) - hop, hop)])
    on = e > e.max() * 0.06
    segs, s = [], None
    for i, v in enumerate(on):
        if v and s is None: s = i
        if not v and s is not None:
            segs.append([s, i]); s = None
    if s is not None: segs.append([s, len(on)])
    merged = []
    for seg in segs:  # merge gaps < 120ms (inside words)
        if merged and seg[0] - merged[-1][1] < 12: merged[-1][1] = seg[1]
        else: merged.append(seg)
    return [(x / 100, y / 100) for x, y in merged]


def word_times(path, text, start):
    """returns [(word, t0, t1)] in timeline seconds"""
    words = text.split()
    segs = speech_segments(path)
    # phrase groups split at punctuation; map phrase groups onto the longest-pause segment groups
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.?!,…]$|\.\.\.$", w): groups.append(cur); cur = []
    if cur: groups.append(cur)
    # merge speech segments down to len(groups) by closing the smallest gaps
    segs = [list(s) for s in segs]
    while len(segs) > len(groups):
        gaps = [segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1)]
        k = int(np.argmin(gaps)); segs[k][1] = segs[k + 1][1]; del segs[k + 1]
    if len(segs) < len(groups):  # not enough pauses: one span, distribute everything
        segs = [[segs[0][0], segs[-1][1]]]; groups = [words]
    out = []
    for g, (s0, s1) in zip(groups, segs):
        wts = np.array([len(re.sub(r"\W", "", w)) + 1.5 for w in g], np.float32)
        edges = s0 + (s1 - s0) * np.concatenate([[0], np.cumsum(wts) / wts.sum()])
        out += [(w, start + edges[i], start + edges[i + 1]) for i, w in enumerate(g)]
    return out


def chunks(wt, maxw=3):
    """group words into display chunks (break on punctuation or after maxw words)"""
    res, cur = [], []
    for w in wt:
        cur.append(w)
        if len(cur) >= maxw or re.search(r"[.?!,…]$", w[0]):
            res.append(cur); cur = []
    if cur: res.append(cur)
    merged = []  # fold 1-word orphans into the previous chunk (max 4 words), unless a pause separates them
    for c in res:
        if merged and len(c) == 1 and len(merged[-1]) <= 3 and c[0][1] - merged[-1][-1][2] < 0.15 \
                and not re.search(r"[.?!…]$", merged[-1][-1][0]):
            merged[-1] = merged[-1] + c
        else:
            merged.append(c)
    return merged


class Captions:
    def __init__(self, items):
        """items: [(vo_path, text, start_time)]"""
        self.ch = []
        for path, text, st in items:
            self.ch += chunks(word_times(path, text, st))
        self.f = font(POPB, 72)

    def draw(self, im, t):
        cur = None
        for i, c in enumerate(self.ch):
            end = min(c[-1][2] + 0.35, self.ch[i + 1][0][1]) if i + 1 < len(self.ch) else c[-1][2] + 0.35
            if c[0][1] - 0.05 <= t < end:
                cur = (c, t - (c[0][1] - 0.05), end - t)
        if cur is None:
            return im
        c, age, left = cur
        f = self.f; sp = f.getlength(" ")
        ws = [w for w, _, _ in c]
        widths = [f.getlength(w) for w in ws]
        tw = sum(widths) + sp * (len(ws) - 1)
        asc, desc = f.getmetrics()
        padx, pady = 40, 22
        pw, ph = tw + padx * 2, asc + desc + pady * 2 - 8
        q = overshoot(min(1, age / 0.18)); s = 0.9 + 0.1 * q
        alpha = min(1, age / 0.08, max(0, left) / 0.12)
        L = Image.new("RGBA", (int(pw) + 60, int(ph) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        # frosted pill (blurred backdrop pasted by caller-side compositing below)
        d.rounded_rectangle([30, 30, 30 + pw, 30 + ph], ph / 2, fill=(12, 12, 14, 150))
        d.rounded_rectangle([30, 30, 30 + pw, 30 + ph], ph / 2, outline=(255, 255, 255, 40), width=2)
        x = 30 + padx
        for (w, t0, t1), wd in zip(c, widths):
            active = t0 <= t < t1 + 0.05
            col = HL if active else (255, 255, 255)
            yb = 30 + pady - 6
            if t < t0:  # upcoming word: dim
                col = (255, 255, 255); a = 0.55
            else:
                a = 1.0
            d.text((x, yb), w, font=f, fill=col + (int(255 * a),))
            x += wd + sp
        L = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.BICUBIC)
        if alpha < 1:
            L.putalpha(L.split()[3].point(lambda v: int(v * alpha)))
        px, py = int(SW / 2 - L.width / 2), int(CY - L.height / 2 + (1 - ease_out(min(1, age / 0.2))) * 18)
        # frost: blur the frame under the pill
        box = (max(0, px + 30), max(0, py + 30), min(SW, px + L.width - 30), min(SH, py + L.height - 30))
        if box[2] > box[0] and box[3] > box[1]:
            reg = im.crop(box).filter(ImageFilter.GaussianBlur(16))
            m = Image.new("L", reg.size, 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, reg.width - 1, reg.height - 1], reg.height / 2, fill=int(255 * alpha))
            im = im.copy(); im.paste(reg, box[:2], m)
        sh = Image.new("RGBA", L.size, (0, 0, 0, 0)); sh.putalpha(L.split()[3].point(lambda v: int(v * 0.35)))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        out = im.convert("RGBA"); out.alpha_composite(sh, (px, py + 8)); out.alpha_composite(L, (px, py))
        return out.convert("RGB")

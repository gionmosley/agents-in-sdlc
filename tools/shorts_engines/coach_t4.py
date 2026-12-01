"""Instant Regrets x dark-studio 'coach' reel style (rough draft).
Paper Bag as the talking head on a moody dark set, lime + white keyword pops (some rotoscoped behind him),
glassmorphism warning cards, a glowing tracked halo, cursor + dialog micro-interaction, blind-slat wipes into the
B-roll, hard 100/115% punch-ins, sub-bass hits, low dark synth pulse. No REC/viewfinder, no word-by-word captions."""
import math, os, sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import sfx
from fx import ease_out, ease_in, overshoot, logo
from short_v4 import whip, grain, vignette, bloom
from short_v3 import zoom, flash, bonk
import regret_meter

HERE = os.path.dirname(os.path.abspath(__file__)); SC = os.path.dirname(HERE)
SW, SH, FPS = 1080, 1920, 30
LIB = "/home/user/agents-in-sdlc/deliverables/reaction_library"
CLIP = f"{SC}/uploads/clipT4.mp4"
LIME = (196, 248, 42); WHITE = (255, 255, 255); RED = (232, 44, 52); INK = (14, 14, 16)
VO = [f"{HERE}/vo/r/r{k}_fix.wav" for k in (34, 35, 36, 37, 38)] + [f"{HERE}/vo/c/c6_fix.wav"]
_WR = json.load(open(f"{SC}/sdraft/vo_words_r.json"))
WORDS = {1: _WR["34"], 2: _WR["35"], 3: _WR["36"], 4: _WR["37"], 5: _WR["38"], 6: _WR["c6"]}
VO_AT = [0.2, 2.1, 4.1, 6.9, 13.9, 17.1]


def w(k, i):
    return VO_AT[k - 1] + WORDS[k][i][1]


A2, B, C, C2, D, E = 2.05, 4.0, 6.7, 9.3, 13.6, 17.0
IMPACT = 11.2   # the casing lands in his collar (graphic beat)
TOTAL = 20.1
SLATS = [B, D]
RAMP = [(B, C, 0.0, 2.0), (C, C2, 0.6, 1.7), (C2, 9.6, 1.7, 1.99), (9.6, 11.6, 1.99, 2.08), (11.6, 12.2, 2.08, 3.1), (12.2, D + 0.4, 3.1, 6.8)]
# talking-head segments: (start, end, reaction file, src start, mask file)
HEADS = [(0.0, A2, "react_01_watch_this.mp4", 0.5, "hook_masks", 0), (A2, B + 0.4, "react_03_facepalm.mp4", 0.9, "facepalm_masks", 0),
         (D - 0.4, E, "react_11_mind_blown.mp4", 0.8, "m_mind", 0.8), (E, TOTAL, "react_04_slow_clap.mp4", 1.0, "clap_masks", 0)]
CLAP_HITS = [E + x - 1.0 for x in (1.32, 2.10, 2.84, 3.58)]
SLAM = CLAP_HITS[3]


# ---------------- sources ----------------
class Stream:
    def __init__(self, path, ss=0.0):
        self.path, self.ss = path, ss
        self.vf = f"fps={FPS},scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH}"
        self.p = None; self.i = -1; self.last = None

    def get(self, lt):
        n = max(0, int(lt * FPS))
        if self.p is None or n < self.i:
            if self.p: self.p.kill()
            self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(self.ss), "-i", self.path, "-vf", self.vf, "-f", "rawvideo",
                                       "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); self.i = -1
        sz = SW * SH * 3
        while self.i < n:
            b = self.p.stdout.read(sz)
            if len(b) < sz: break
            self.last = np.frombuffer(b, np.uint8).reshape(SH, SW, 3); self.i += 1
        return self.last


HS = [Stream(f"{LIB}/{h[2]}", h[3]) for h in HEADS]
HM = [np.load(f"{SC}/sdraft/{h[4]}.npy") for h in HEADS]


def read_all(path, vf, w_, h_):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    n = len(raw) // (w_ * h_ * 3)
    return np.frombuffer(raw, np.uint8)[: n * w_ * h_ * 3].reshape(n, h_, w_, 3)


CL = read_all(CLIP, "fps=25,scale=720:1282,crop=720:1270", 720, 1270)


def moody(a, sat=0.78):
    """crushed, teal/charcoal shadows, warm preserved highlights"""
    a = a.astype(np.float32) / 255
    l = a.mean(2, keepdims=True)
    a = l + (a - l) * sat
    a = np.clip((a - 0.06) * 1.12, 0, 1) ** 1.12
    sh = np.clip(1 - l * 2, 0, 1); hi = np.clip(l * 1.7 - 0.7, 0, 1)
    a += sh * np.array([-0.02, 0.01, 0.03]) + hi * np.array([0.035, 0.015, -0.02])
    return np.clip(a * 255, 0, 255).astype(np.uint8)


def clip_t(t):
    for a, b, c0, c1 in RAMP:
        if a <= t < b:
            return c0 + (c1 - c0) * (t - a) / (b - a)
    return RAMP[-1][3]


def broll(t):
    i = int(np.clip(round(clip_t(t) * 25), 0, len(CL) - 1))
    f = Image.fromarray(moody(CL[i])).resize((1088, 1920), Image.BICUBIC).crop((4, 0, 1084, 1920))
    return vignette(f, 0.45)


# ---------------- dark studio set ----------------
_BG = None


def studio():
    global _BG
    if _BG is None:
        yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
        r = np.sqrt(((xx - 540) / 760) ** 2 + ((yy - 700) / 1000) ** 2)
        a = np.stack([30 - 16 * r, 31 - 16 * r, 34 - 15 * r], 2)
        a += 34 * np.exp(-(((xx - 540) / 420) ** 2 + ((yy - 640) / 520) ** 2))[..., None] * np.array([1.0, 0.82, 0.64])  # warm backlight
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        ov = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rectangle([-40, 420, 250, 860], fill=(150, 92, 58, 120))       # out-of-focus wall art (warm)
        d.rectangle([-40, 450, 220, 830], fill=(40, 70, 78, 140))
        d.rectangle([860, 300, 1130, 700], fill=(70, 96, 104, 110))      # cool panel right
        for k in range(9):                                               # plant silhouette
            ang = -1.2 + k * 0.28; L = 330 + 40 * (k % 3)
            x0, y0 = 980, 1350
            d.ellipse([x0 + math.cos(ang) * L - 70, y0 + math.sin(ang) * L - 30, x0 + math.cos(ang) * L + 70, y0 + math.sin(ang) * L + 30],
                      fill=(12, 22, 16, 200))
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(38)))
        _BG = im.convert("RGB")
    return _BG


def head_seg(t):
    for i, h in enumerate(HEADS):
        if h[0] <= t < h[1]:
            return i
    return len(HEADS) - 1


def bag_bbox(fr):
    f16 = fr[::4, ::4].astype(np.int16)
    brown = ((f16[..., 0] - f16[..., 2]) > 38) & (f16[..., 0] > 90)
    ys, xs = np.where(brown)
    if len(ys) < 50:
        return None
    return xs.min() * 4, ys.min() * 4, xs.max() * 4, np.percentile(ys, 97) * 4


def head_layers(t):
    """graded Paper Bag cutout (low-key: light falls off down his body) + matte + bag bbox"""
    i = head_seg(t); lt = t - HEADS[i][0]
    fr = HS[i].get(lt)
    M = HM[i]; j = int(np.clip((lt + HEADS[i][5]) * FPS, 0, len(M) - 1))
    m = np.median(M[max(0, j - 1): j + 2].astype(np.float32), 0) / 255
    m = np.clip((m - 0.35) / 0.3, 0, 1)
    bb = bag_bbox(fr)
    if bb:
        m[: max(0, int(bb[1]) // 2 - 2)] = 0
    mk = Image.fromarray((m * 255).astype(np.uint8)).resize((SW, SH), Image.BILINEAR).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.5))
    a = moody(fr, 0.9).astype(np.float32)
    fall = np.clip(1.05 - np.clip((np.arange(SH) - 1150) / 750, 0, 1) * 0.6, 0.4, 1.05)[:, None, None]
    a = a * fall
    # warm rim / light wrap on the matte edge
    ma = np.asarray(mk, np.float32) / 255
    edge = np.clip(ma - np.asarray(mk.filter(ImageFilter.MinFilter(9)), np.float32) / 255, 0, 1)
    a += edge[..., None] * np.array([90, 60, 30])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), mk, bb


# ---------------- type ----------------
_F = {}


def F(size, var):
    k = (size, var)
    if k not in _F:
        f = ImageFont.truetype(f"{HERE}/fonts/Inter.ttf", size); f.set_variation_by_name(var); _F[k] = f
    return _F[k]


_TI = {}


def timg(s, size, var, col, accent=False):
    k = (s, size, var, col, accent)
    if k in _TI:
        return _TI[k]
    f = F(size, var)
    im = Image.new("RGBA", (int(f.getlength(s)) + 120, int(size * 1.6) + 80), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((60, 30), s, font=f, fill=col + (255,))
    im = im.crop(im.getbbox())
    pad = 36; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad + (24 if accent else 0)), (0, 0, 0, 0))
    oy = pad + (24 if accent else 0)
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 200), (pad + 4, oy + 8), im.split()[3])
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); out.alpha_composite(im, (pad, oy))
    if accent:   # red accent tab on the top-left
        ImageDraw.Draw(out).rounded_rectangle([pad, pad - 4, pad + 70, pad + 8], 4, fill=RED + (255,))
    _TI[k] = out
    return out


def put(base, img, cx, cy, s=1.0, a=1.0):
    if a <= 0.01 or s <= 0.02:
        return
    if abs(s - 1) > 0.01:
        img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BICUBIC)
    if a < 0.99:
        img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v * a)))
    base.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def popk(t, t0, d=0.15):
    if t < t0:
        return 0, 0
    p = min(1, (t - t0) / d)
    return 0.8 + 0.2 * ease_out(p), min(1, p * 2.5)


# groups: (start, end, [(text, size, weight, colour, accent, start)], centre y, behind)
G = [(w(1, 0), w(1, 3), [("If your", 64, "Bold", WHITE, False, w(1, 0)), ("COLLAR", 150, "Black", LIME, False, w(1, 2))], 1430, False),
     (w(1, 3), A2, [("catches", 64, "Bold", WHITE, False, w(1, 3)), ("HOT BRASS", 136, "Black", LIME, False, w(1, 4) - 0.05)], 1430, False),
     (A2, B, [("your range day", 64, "Bold", WHITE, False, w(2, 0)), ("is failing", 140, "Black", LIME, True, w(2, 3))], 1430, False),
     (w(3, 0), C, [("EXHIBIT A", 110, "Black", LIME, True, w(3, 0)), ("the open collar", 64, "Bold", WHITE, False, w(3, 2))], 400, False),
     (w(4, 0), C2, [("EXHIBIT B", 110, "Black", LIME, True, w(4, 0)), ("the hot brass", 64, "Bold", WHITE, False, w(4, 2))], 400, False),
     (w(5, 0), w(5, 4), [("Finger off the trigger.", 66, "Bold", WHITE, False, w(5, 0))], 1430, False),
     (w(5, 4), E, [("the brass is", 64, "Bold", WHITE, False, w(5, 4))], 1400, False),
     (w(5, 7) - 0.05, E, [("UNDEFEATED", 200, "Black", LIME, False, w(5, 7) - 0.05)], 345, True),
     (w(6, 0), TOTAL, [("follow for more", 64, "Bold", WHITE, False, w(6, 0)), ("INSTANT REGRETS", 92, "Black", LIME, False, w(6, 3))], 1160, False)]


def draw_groups(base, t, behind):
    for a, b, items, cy, bh in G:
        if bh != behind or not (a <= t < b):
            continue
        ims = [timg(s, sz, wt, col, acc) for s, sz, wt, col, acc, _ in items]
        if bh:   # one huge word behind him, fitted to width
            im = ims[0]; sc_fit = min(1.0, 860 / im.width)
            s, al = popk(t, items[0][5], 0.2)
            put(base, im, 540, cy, s * sc_fit, al); continue
        hgt = sum(i.height for i in ims) - 30 * (len(ims) - 1); y = cy - hgt / 2
        for im, it in zip(ims, items):
            s, al = popk(t, it[5])
            put(base, im, 540, y + im.height / 2, s, al); y += im.height - 30


# ---------------- UI ----------------
def glass_card(base, t, t0, cy, icon, text):
    if t < t0:
        return
    p = ease_out(min(1, (t - t0) / 0.3)); y = cy + 70 * (1 - p)
    w_, h_ = 760, 124; x0 = 540 - w_ / 2; y0 = y - h_ / 2
    box = (int(x0), int(y0), int(x0 + w_), int(y0 + h_))
    frost = base.crop(box).filter(ImageFilter.GaussianBlur(22))
    frost = Image.blend(frost.convert("RGB"), Image.new("RGB", frost.size, (24, 18, 20) if icon == "warn" else (18, 18, 22)), 0.55).convert("RGBA")
    m = Image.new("L", frost.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w_ - 1, h_ - 1], 30, fill=int(255 * p))
    sh = Image.new("RGBA", (w_ + 120, h_ + 120), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([60, 74, 60 + w_, 74 + h_], 30, fill=(0, 0, 0, int(140 * p)))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)), (box[0] - 60, box[1] - 60))
    base.paste(frost, box[:2], m)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle(box, 30, outline=(255, 255, 255, int(70 * p)), width=2)
    ix, iy = box[0] + 66, box[1] + h_ / 2
    if icon == "warn":
        d.polygon([(ix, iy - 30), (ix + 34, iy + 27), (ix - 34, iy + 27)], fill=RED + (int(255 * p),))
        d.rectangle([ix - 3, iy - 12, ix + 3, iy + 10], fill=WHITE + (int(255 * p),)); d.ellipse([ix - 4, iy + 14, ix + 4, iy + 21], fill=WHITE + (int(255 * p),))
    else:
        d.ellipse([ix - 30, iy - 30, ix + 30, iy + 30], fill=(70, 70, 78, int(255 * p)))
        for s_ in (1, -1):
            d.line([(ix - 13, iy - 13 * s_), (ix + 13, iy + 13 * s_)], fill=WHITE + (int(255 * p),), width=7)
    d.text((box[0] + 126, iy), text, font=F(50, "SemiBold"), fill=WHITE + (int(255 * p),), anchor="lm")


def cursor(base, x, y, click=False):
    ov = Image.new("RGBA", (120, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.polygon([(20, 10), (20, 98), (42, 78), (58, 112), (72, 106), (57, 72), (86, 72)], fill=WHITE + (255,), outline=INK + (255,), width=4)
    if click: ov = ov.resize((102, 119))
    base.alpha_composite(ov, (int(x - 20), int(y - 10)))


DLG0, CLICK = 8.4, 9.12


def dialog(base, t):
    if not (DLG0 <= t < C2 + 0.05):
        return
    p = overshoot(min(1, (t - DLG0) / 0.3)); out = ease_in(min(1, max(0, (t - (C2 - 0.12)) / 0.15)))
    w_, h_ = 780, 330
    card = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, w_ - 1, h_ - 1], 40, fill=(28, 28, 32, 238), outline=(255, 255, 255, 60), width=2)
    d.text((w_ / 2, 78), "Close the collar?", font=F(54, "Bold"), fill=WHITE + (255,), anchor="mm")
    d.text((w_ / 2, 140), "This action cannot be undone.", font=F(36, "Medium"), fill=(160, 160, 170, 255), anchor="mm")
    pressed = t >= CLICK
    d.rounded_rectangle([50, 205, 370, 290], 42, fill=(62, 62, 70, 255)); d.text((210, 248), "Cancel", font=F(42, "SemiBold"), fill=WHITE + (255,), anchor="mm")
    bx = (410, 205, 730, 290) if not pressed else (418, 211, 722, 284)
    d.rounded_rectangle(bx, 42, fill=LIME + (255,)); d.text((570, 248), "Skip", font=F(44, "Bold"), fill=INK + (255,), anchor="mm")
    s = (0.85 + 0.15 * p) * (1 - 0.25 * out)
    card = card.resize((int(w_ * s), int(h_ * s)), Image.BICUBIC)
    if out: card.putalpha(card.split()[3].point(lambda v: int(v * (1 - out))))
    sh = Image.new("RGBA", (card.width + 160, card.height + 160), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([80, 100, 80 + card.width, 100 + card.height], 40, fill=(0, 0, 0, 160))
    cx, cy = 540, 1180
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)), (int(cx - card.width / 2 - 80), int(cy - card.height / 2 - 80)))
    base.alpha_composite(card, (int(cx - card.width / 2), int(cy - card.height / 2)))
    if t >= DLG0 + 0.15 and not out:
        q = ease_out(min(1, (t - (DLG0 + 0.15)) / (CLICK - DLG0 - 0.2)))
        tx, ty = cx + (570 - w_ / 2) * s, cy + (248 - h_ / 2) * s
        cursor(base, 900 + (tx - 900) * q, 1560 + (ty - 1560) * q, CLICK <= t < CLICK + 0.1)


def halo(base, t, bb, t0):
    """glowing golden ring tracked around his head (drawn behind him)"""
    if bb is None or t < t0:
        return
    p = ease_out(min(1, (t - t0) / 0.35))
    cx, cy = (bb[0] + bb[2]) / 2, bb[1] + (bb[3] - bb[1]) * 0.42
    rx, ry = (bb[2] - bb[0]) * 0.78 * (0.7 + 0.3 * p), (bb[3] - bb[1]) * 0.66 * (0.7 + 0.3 * p)
    g = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(255, 196, 70, int(255 * p)), width=10)
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(3)))
    base.alpha_composite(g)


# ---------------- scenes ----------------
def talking(t):
    subj, mk, bb = head_layers(t)
    base = studio().convert("RGBA")
    draw_groups(base, t, behind=True)
    if A2 <= t < B:
        halo(base, t, bb, w(2, 3))
    if D <= t < E:
        halo(base, t, bb, w(5, 7))
    fg = subj.convert("RGBA"); fg.putalpha(mk); base.alpha_composite(fg)
    draw_groups(base, t, behind=False)
    if t >= E:
        im = base.convert("RGB")
        m0 = E + 0.4; fill = min(1, max(0, (t - m0) / (SLAM - m0)))
        im = regret_meter.draw(im, 6, "BRASS WINS", fill, t, (t - SLAM) if t >= SLAM else None)
        return logo(im, "word", 300, (540, 160), alpha=min(1, (t - E) * 3), color="white")
    return base.convert("RGB")


# ---- hot brass emphasis: slow-mo punch-in, ring on the real casing streak, then a drawn casing riding
# a dotted arc from the ejection port into the back of his collar ----
CAS0, CAS1 = 9.75, IMPACT          # graphic casing flight
CAS_ZOOM = (9.6, 11.95)             # punch-in window


def cpt(x, y):
    """clip pixel (720x1280) -> broll frame pixel (1080x1920)"""
    return x * 1088 / 720 - 4, (y * 1282 / 1280 - 6) * 1088 / 720


def arc_pt(p):
    (x0, y0), (x2, y2), (x1, y1) = cpt(372, 418), cpt(172, 452), cpt(300, 290)
    return ((1 - p) ** 2 * x0 + 2 * (1 - p) * p * x1 + p * p * x2, (1 - p) ** 2 * y0 + 2 * (1 - p) * p * y1 + p * p * y2)


def casing_sprite(ang):
    c = Image.new("RGBA", (130, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([28, 48, 102, 82], 8, fill=(222, 172, 60, 255), outline=(255, 255, 255, 255), width=4)
    d.rectangle([92, 48, 102, 82], fill=(160, 112, 30, 255)); d.line([(36, 56), (88, 56)], fill=(255, 236, 160, 255), width=4)
    return c.rotate(ang, Image.BICUBIC)


def hot_brass(base, t):
    if not (CAS_ZOOM[0] <= t < CAS_ZOOM[1] + 0.3):
        return
    ov = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # lime ring on the real casing streak as it leaves the port
    if t < CAS0 + 0.25:
        cx, cy = cpt(372, 418); r = 34 + 8 * math.sin(t * 20)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=LIME + (255,), width=6)
    p = min(1, max(0, (t - CAS0) / (CAS1 - CAS0)))
    if CAS0 <= t:
        n = 26
        for i in range(n):                       # dotted path drawn ahead of the casing
            q = i / (n - 1)
            if q > min(1, p + 0.35): break
            x, y = arc_pt(q); a = 255 if q <= p else 110
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=LIME + (a,))
        if p < 1:
            x, y = arc_pt(p)
            glow = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([x - 40, y - 40, x + 40, y + 40], fill=(255, 170, 60, 150))
            base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
            sp = casing_sprite(-720 * p); ov.alpha_composite(sp, (int(x - 65), int(y - 65)))
    if t >= CAS1:                                 # landing: red pulse on the collar + tag
        x, y = arc_pt(1); q = min(1, (t - CAS1) / 0.35)
        for k in range(2):
            r = 30 + 90 * ((q + k * 0.5) % 1); a = int(255 * (1 - ((q + k * 0.5) % 1)))
            d.ellipse([x - r, y - r, x + r, y + r], outline=RED + (a,), width=8)
    base.alpha_composite(ov)
    if t >= CAS1 - 0.05:
        sc, al = popk(t, CAS1 - 0.05, 0.18)
        tag = timg("HOT BRASS", 60, "Black", LIME, True)
        zx, _ = cpt(300, 400); _, y = arc_pt(1); put(base, tag, zx, y - 215, sc, al)


def bscene(t):
    base = broll(t).convert("RGBA")
    draw_groups(base, t, behind=False)
    if B <= t < C:
        glass_card(base, t, w(3, 2) + 0.35, 1330, "warn", "collar gap?")
        glass_card(base, t, w(3, 2) + 0.85, 1480, "x", "crew neck?")
    dialog(base, t)
    hot_brass(base, t)
    return base.convert("RGB")


def scene(t):
    return bscene(t) if B <= t < D else talking(t)


def slat_wipe(t, c):
    """vertical blind-slat wipe from the outgoing to the incoming scene"""
    p = (t - (c - 0.05)) / 0.4
    old, new = scene(c - 0.04), scene(t)
    N = 12; sw_ = SW // N
    out = old.copy(); mask = Image.new("L", (SW, SH), 0); d = ImageDraw.Draw(mask)
    for i in range(N):
        q = ease_in(np.clip(p * 1.6 - i * 0.05, 0, 1))
        x0 = i * sw_; d.rectangle([x0, 0, x0 + int(sw_ * q), SH], fill=255)
    out.paste(new, (0, 0), mask)
    return out


def zoom_level(t):
    """hard 100/115% punch-ins on keyword changes"""
    keys = [w(1, 2), w(1, 4), A2, w(2, 3), w(3, 0), C, C2, IMPACT, w(5, 0), w(5, 7), E, w(6, 3)]
    n = sum(1 for k in keys if t >= k)
    return 1.12 if n % 2 else 1.0


def frame(t):
    in_slat = next((c for c in SLATS if c - 0.05 <= t < c + 0.35), None)
    im = slat_wipe(t, in_slat) if in_slat else scene(t)
    s = zoom_level(t) + 0.02 * ((t % 3) / 3)
    cy = 820 if not (B <= t < D) else 1000
    if CAS_ZOOM[0] <= t < CAS_ZOOM[1]:
        q = ease_out(min(1, (t - CAS_ZOOM[0]) / 0.35)) * (1 - ease_in(max(0, (t - (CAS_ZOOM[1] - 0.3)) / 0.3)))
        zx, zy = cpt(300, 400)
        im = scene(t) if not next((c for c in SLATS if c - 0.05 <= t < c + 0.35), None) else im
        im = zoom(im, 1 + 0.75 * q, 540 + (zx - 540) * q, 1000 + (zy - 1000) * q)
        if 0 <= t - IMPACT < 0.45:
            d = t - IMPACT; sh = int(14 * (1 - d / 0.45) * math.sin(d * 70)); im = zoom(im, 1 + 0.08 * (1 - d / 0.45), dx=sh, dy=-sh)
        return grain(im, t)
    if 0 <= t - IMPACT < 0.45:
        d = t - IMPACT; s += 0.18 * (1 - ease_out(d / 0.45))
        sh = int(14 * (1 - d / 0.45) * math.sin(d * 70)); im = zoom(im, s, 540, cy, dx=sh, dy=-sh)
        im = flash(im, 0.25 * max(0, 1 - d / 0.1))
    else:
        im = zoom(im, s, 540, cy)
    if 0 <= t - C2 < 0.14:
        im = whip(im, 380 * (1 - (t - C2) / 0.14))
    return grain(im, t)


# ---------------- audio ----------------
def pcm(path, ss=None, d=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(d)] if d else []) + \
          ["-i", path, "-f", "s16le", "-ac", "2", "-ar", str(sfx.SR), "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.int16)
    return a[: len(a) // 2 * 2].reshape(-1, 2).astype(np.float32) / 32768


def synth_pulse(d, bpm=96):
    """low dark tech pulse: sub on the beat, filtered 16th synth pulse, soft ticks"""
    SR = sfx.SR; n = int(d * SR); out = np.zeros(n); beat = 60 / bpm
    mt = lambda m: 440 * 2 ** ((m - 69) / 12)
    roots = [38, 38, 34, 36]
    def add(x, at, g):
        i = int(at * SR)
        if 0 <= i < n:
            m = min(len(x), n - i); out[i:i + m] += x[:m] * g
    k = 0
    while k * beat < d:
        r = roots[(k // 8) % 4]; t0 = k * beat
        tt = sfx.t(beat * 0.95)
        add(np.sin(2 * np.pi * mt(r - 12) * tt) * np.exp(-tt * 3) * np.minimum(tt / 0.01, 1), t0, 0.5)
        for s_ in range(4):
            tt2 = sfx.t(beat / 4 * 0.8); f = mt(r + 12 + (7 if s_ == 2 else 0))
            saw = 2 * ((f * tt2) % 1) - 1
            add(saw * np.exp(-tt2 * 18), t0 + s_ * beat / 4, 0.08)
        add(sfx.hat(0.03), t0 + beat / 2, 0.08)
        k += 1
    return sfx.lp_fast(out, 1400) + sfx.lp_fast(np.random.default_rng(2).standard_normal(n), 2000) * 0.004


def sub_hit(d=0.9):
    tt = sfx.t(d); f = 42 + 50 * np.exp(-tt * 12)
    return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / sfx.SR) * 1.8) * np.exp(-tt * 3)


def pop():
    tt = sfx.t(0.07); f = 1100 - 4000 * tt
    return np.sin(2 * np.pi * np.cumsum(f) / sfx.SR) * np.exp(-tt * 50) * 0.6


def chime():
    tt = sfx.t(0.6)
    return (np.sin(2 * np.pi * 1318 * tt) + 0.6 * np.sin(2 * np.pi * 1760 * tt) * (tt > 0.08)) * np.exp(-tt * 6) * 0.4


def build_audio(path):
    SR = sfx.SR; N = int(TOTAL * SR); fxb = sfx.Mix(TOTAL); vob = sfx.Mix(TOTAL)
    mus = synth_pulse(TOTAL + 0.5)[:N]
    for a, b, items, *_ in G:
        for it in items:
            fxb.add(pop(), it[5], 0.35)
            if it[3] == LIME and it[1] >= 136:
                fxb.add(sfx.whoosh(0.22), it[5] - 0.12, 0.3)
    for k in [w(1, 4), w(2, 3), IMPACT, w(5, 7)]:
        fxb.add(sub_hit(), k, 0.75)
    for c in SLATS:
        fxb.add(sfx.whoosh(0.4), c - 0.1, 0.45)
        for i in range(12):
            fxb.add(sfx.tick(), c + i * 0.025, 0.08)
    for c in [C, C2, E]:
        fxb.add(sfx.whoosh(0.25), c - 0.12, 0.45)
    fxb.add(sfx.whoosh(0.3), w(3, 2) + 0.3, 0.35); fxb.add(pop(), w(3, 2) + 0.4, 0.4)
    fxb.add(sfx.whoosh(0.3), w(3, 2) + 0.8, 0.35); fxb.add(pop(), w(3, 2) + 0.9, 0.4)
    fxb.add(chime(), DLG0, 0.5); fxb.add(sfx.tick(), CLICK, 0.7)
    fxb.add(bonk(), IMPACT, 0.7); fxb.add(sfx.kick(0.4, 110, 40), IMPACT, 0.6)
    # clip audio through the ramps
    ca = pcm(CLIP)
    for a, b, c0, c1 in RAMP:
        i0, i1 = int(a * SR), int(b * SR)
        src = (c0 + (c1 - c0) * (np.arange(i1 - i0) / (i1 - i0))) * SR
        fxb.add(ca[np.clip(src.astype(int), 0, len(ca) - 1)], a, 0.15)   # quiet: clip has range chatter
    fxb.add(pcm(f"{LIB}/react_04_slow_clap.mp4", 1.0, TOTAL - E), E, 1.2)
    m0 = E + 0.4
    for k in range(1, 7):
        fxb.add(sfx.tick(), m0 + (SLAM - m0) * k / 6, 0.3)
    for v, at in zip(VO, VO_AT):
        vob.add(pcm(v), at, 1.0)
    fx_ = fxb.buf[:N]; vo = vob.buf[:N]
    env = np.convolve(np.abs(vo).max(1), np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
    duck = 1 - 0.5 * np.clip(env / (env.max() + 1e-9) * 4, 0, 1)
    fx_ = fx_ / (np.abs(fx_).max() + 1e-9); mus = mus / (np.abs(mus).max() + 1e-9)
    mix = (fx_ * 0.6 + np.stack([mus, mus], 1) * 0.22) * duck[:, None] + vo / (np.abs(vo).max() + 1e-9) * 0.95
    mix = np.tanh(mix * 1.2) / np.tanh(1.2)
    fade = np.ones(N); fade[-int(0.35 * SR):] = np.linspace(1, 0, int(0.35 * SR))
    open(path, "wb").write((mix * fade[:, None] * 32767 * 0.92).astype(np.int16).tobytes())


def render(out):
    raw = out + ".raw"; build_audio(raw)
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}", "-r", str(FPS),
                          "-i", "-", "-f", "s16le", "-ar", str(sfx.SR), "-ac", "2", "-i", raw,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out],
                         stdin=subprocess.PIPE)
    for fi in range(n):
        p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(raw)


if __name__ == "__main__":
    print(f"impact {IMPACT:.2f} slam {SLAM:.2f} total {TOTAL}")
    if sys.argv[1] == "--preview":
        ts = [float(x) for x in sys.argv[3:]]
        ims = [frame(x).resize((270, 480)) for x in ts]
        s = Image.new("RGB", (280 * len(ims), 480), "gray")
        for i, x in enumerate(ims): s.paste(x, (i * 280, 0))
        s.save(sys.argv[2])
    else:
        render(sys.argv[1]); print("done", sys.argv[1])

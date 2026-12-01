"""Shared toolkit for the 'night-desk ring' and 'studio + app-UI hybrid' Instant Regrets styles, for any clip."""
import math, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import sfx
from fx import ease_out, ease_in, overshoot, logo
from short_v4 import whip, grain, vignette
from short_v3 import zoom, flash, bonk
import regret_meter

HERE = os.path.dirname(os.path.abspath(__file__)); SC = os.path.dirname(HERE)
SW, SH, FPS = 1080, 1920, 30
LIB = "/home/user/agents-in-sdlc/deliverables/reaction_library"
COV = "/home/user/agents-in-sdlc/deliverables/shorts_thumbnails"
RED = (238, 36, 36); WHITE = (255, 255, 255); INK = (18, 18, 22); GREY = (110, 112, 120)
CYAN = (92, 226, 255); MAG = (232, 70, 170); LIME = (196, 248, 42)
CTA_VO = f"{HERE}/vo/c/c6_tight.wav"


def vo_words(path_json):
    return {int(k): v for k, v in json.load(open(path_json)).items()}


def spring(p):
    return 1 - math.exp(-6 * p) * math.cos(11 * p) if p < 1.5 else 1.0


# ---------------- grading ----------------
def moody(a, sat=0.85):
    a = a.astype(np.float32) / 255
    l = a.mean(2, keepdims=True)
    a = l + (a - l) * sat
    a = np.clip((a - 0.05) * 1.1, 0, 1) ** 1.08
    sh = np.clip(1 - l * 2, 0, 1); hi = np.clip(l * 1.7 - 0.7, 0, 1)
    a += sh * np.array([-0.02, 0.01, 0.03]) + hi * np.array([0.035, 0.015, -0.02])
    return np.clip(a * 255, 0, 255).astype(np.uint8)


# ---------------- sources ----------------
class Stream:
    def __init__(self, path, ss=0.0, vf=None, size=(SW, SH)):
        self.path, self.ss, self.size = path, ss, size
        self.vf = vf or f"fps={FPS},scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH}"
        self.p = None; self.i = -1; self.last = None

    def get(self, lt):
        n = max(0, int(lt * FPS + 1e-6))
        if self.p is None or n < self.i:
            if self.p: self.p.kill()
            self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(self.ss), "-i", self.path, "-vf", self.vf, "-f", "rawvideo",
                                       "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); self.i = -1
        sz = self.size[0] * self.size[1] * 3
        while self.i < n:
            b = self.p.stdout.read(sz)
            if len(b) < sz: break
            self.last = np.frombuffer(b, np.uint8).reshape(self.size[1], self.size[0], 3); self.i += 1
        return self.last


class Clip:
    """fail clip held in memory at native size; frame(ct) -> graded 1080x1920 cover crop"""

    def __init__(self, path, crop_x=0.5, max_t=None):
        info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                               "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
        self.w, self.h = int(info[0]), int(info[1]); num, den = info[2].split("/"); self.fps = float(num) / float(den)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path] + (["-t", str(max_t)] if max_t else []) +
                             ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        n = len(raw) // (self.w * self.h * 3)
        self.F = np.frombuffer(raw, np.uint8)[: n * self.w * self.h * 3].reshape(n, self.h, self.w, 3)
        self.path, self.crop_x = path, crop_x

    def raw(self, ct):
        return self.F[int(np.clip(round(ct * self.fps), 0, len(self.F) - 1))]

    def full(self, ct, warm=False, sat=0.88):
        a = moody(self.raw(ct), sat).astype(np.float32)
        if warm: a = a * np.array([1.06, 0.99, 0.9])
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        s = max(SW / self.w, SH / self.h); W, H = int(round(self.w * s)), int(round(self.h * s))
        im = im.resize((W, H), Image.BICUBIC); x0 = int((W - SW) * self.crop_x); y0 = (H - SH) // 2
        return im.crop((x0, y0, x0 + SW, y0 + SH))

    def window(self, ct, w_, h_, sat=0.92):
        """cover-fit into a w_ x h_ window (phone screens, thumbnails)"""
        im = Image.fromarray(moody(self.raw(ct), sat))
        s = max(w_ / self.w, h_ / self.h); W, H = int(round(self.w * s)), int(round(self.h * s))
        im = im.resize((W, H), Image.BICUBIC); x0 = int((W - w_) * self.crop_x); y0 = (H - h_) // 2
        return im.crop((x0, y0, x0 + w_, y0 + h_))


def ramp_t(ramp, t):
    for a, b, c0, c1 in ramp:
        if a <= t < b:
            return c0 + (c1 - c0) * (t - a) / (b - a)
    return ramp[-1][3] if t >= ramp[-1][1] else ramp[0][2]


# ---------------- scorecard (react_10): number on the blank page ----------------
_SB = None


def score_box(j):
    global _SB
    if _SB is None:
        arr = np.load(f"{SC}/sdraft/scorecard_boxes.npy"); _SB = {int(r[0]): r[1:].astype(float) for r in arr}
    if not (86 <= j <= 133):
        return None
    ks = [k for k in range(j - 2, j + 3) if k in _SB and 86 <= k <= 133]
    if not ks: return None
    return np.mean([_SB[k] for k in ks], 0)


def page_box_any(j):
    """page box for any frame where it was detected (wider window than the score overlay)"""
    global _SB
    if _SB is None: score_box(100)
    ks = [k for k in range(j - 1, j + 2) if k in _SB]
    return np.mean([_SB[k] for k in ks], 0) if ks else None


def put_score(fr, j, score):
    """draw a marker-style score on the held blank page of the scorecard reaction frame"""
    bb = score_box(j)
    if bb is None:
        return fr
    x0, y0, x1, y1 = bb
    a = min(1.0, (j - 86) / 4) * min(1.0, (133 - j) / 4)
    im = Image.fromarray(fr).convert("RGBA")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    h = y1 - y0; f = F(int(h * 0.56), "Black"); f2 = F(int(h * 0.14), "Bold")
    cx = (x0 + x1) / 2
    d.text((cx, y0 + h * 0.44), str(score), font=f, fill=(196, 24, 30, int(235 * a)), anchor="mm")
    d.text((cx, y0 + h * 0.82), "/ 10", font=f2, fill=(30, 30, 34, int(210 * a)), anchor="mm")
    im.alpha_composite(lay.rotate(-1.5, Image.BICUBIC, center=(cx, (y0 + y1) / 2)))
    return np.asarray(im.convert("RGB"))


# ---------------- Paper Bag head (cutout) ----------------
class Head:
    def __init__(self, file, ss, mask, mask_t0=0.0, score=None):
        self.st = Stream(f"{LIB}/{file}", ss); self.ss = ss
        self.M = np.load(f"{SC}/sdraft/{mask}.npy"); self.mt0 = mask_t0; self.score = score

    def layers(self, lt, warm=(1.0, 1.0, 1.0), fall=True):
        fr = self.st.get(lt)
        j_abs = int(round((self.ss + lt) * FPS))
        if self.score is not None:
            fr = put_score(fr, j_abs, self.score)
        j = int(np.clip(round((self.ss + lt - self.mt0) * FPS), 0, len(self.M) - 1))
        m = np.median(self.M[max(0, j - 1): j + 2].astype(np.float32), 0) / 255
        m = np.clip((m - 0.35) / 0.3, 0, 1)
        f16 = fr[::4, ::4].astype(np.int16)
        brown = ((f16[..., 0] - f16[..., 2]) > 38) & (f16[..., 0] > 90)
        ys, xs = np.where(brown)
        bb = (xs.min() * 4, ys.min() * 4, xs.max() * 4, np.percentile(ys, 97) * 4) if len(ys) > 50 else None
        if bb: m[: max(0, int(bb[1]) // 2 - 2)] = 0
        mk = Image.fromarray((m * 255).astype(np.uint8)).resize((SW, SH), Image.BILINEAR).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.5))
        if self.score is not None:   # the held notepad is part of him: keep it in the matte
            pb = page_box_any(j_abs)
            if pb is not None:
                pm = Image.new("L", (SW, SH), 0); ImageDraw.Draw(pm).rounded_rectangle([pb[0] - 6, pb[1] - 30, pb[2] + 8, pb[3] + 8], 10, fill=255)
                mk = Image.fromarray(np.maximum(np.asarray(mk), np.asarray(pm.filter(ImageFilter.GaussianBlur(2)))))
        a = moody(fr, 0.9).astype(np.float32) * np.array(warm)
        if fall:
            a = a * np.clip(1.05 - np.clip((np.arange(SH) - 1150) / 750, 0, 1) * 0.6, 0.4, 1.05)[:, None, None]
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), mk, bb


def place_subject(subj, mk, scale, rim_left=None, rim_right=None):
    sj = subj.resize((int(SW * scale), int(SH * scale)), Image.BICUBIC); m = mk.resize(sj.size, Image.BILINEAR)
    ma = np.asarray(m, np.float32) / 255
    edge = np.clip(ma - np.asarray(m.filter(ImageFilter.MinFilter(9)), np.float32) / 255, 0, 1)
    u = np.linspace(0, 1, sj.width)[None, :]
    s2 = np.asarray(sj, np.float32)
    if rim_left: s2 = s2 + (edge * (1 - u) ** 2)[..., None] * np.array(rim_left)
    if rim_right: s2 = s2 + (edge * u ** 2)[..., None] * np.array(rim_right)
    fg = Image.fromarray(np.clip(s2, 0, 255).astype(np.uint8)).convert("RGBA"); fg.putalpha(m)
    return fg


# ---------------- type ----------------
_F = {}


def F(size, var):
    k = (size, var)
    if k not in _F:
        f = ImageFont.truetype(f"{HERE}/fonts/Inter.ttf", size); f.set_variation_by_name(var); _F[k] = f
    return _F[k]


_TI = {}


def timg(s, size, var, col):
    k = (s, size, var, col)
    if k in _TI: return _TI[k]
    f = F(size, var)
    im = Image.new("RGBA", (int(f.getlength(s)) + 120, int(size * 1.6) + 80), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((60, 30), s, font=f, fill=col + (255,)); im = im.crop(im.getbbox())
    pad = 36; out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 200), (pad + 4, pad + 8), im.split()[3])
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); out.alpha_composite(im, (pad, pad))
    _TI[k] = out
    return out


def put(base, img, cx, cy, s=1.0, a=1.0):
    if a <= 0.01 or s <= 0.02: return
    if abs(s - 1) > 0.01:
        img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BICUBIC)
    if a < 0.99:
        img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v * a)))
    base.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def popk(t, t0, d=0.15):
    if t < t0: return 0, 0
    p = min(1, (t - t0) / d)
    return 0.8 + 0.2 * ease_out(p), min(1, p * 2.5)


_CW = {}


def cap_word(wd, size=62):
    if (wd, size) not in _CW:
        f = F(size, "Bold"); im = Image.new("RGBA", (int(f.getlength(wd)) + 72, 150), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((36, 100), wd, font=f, fill=WHITE + (255,), anchor="ls")
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 210), (4, 8), im.split()[3])
        out = sh.filter(ImageFilter.GaussianBlur(10)); out.alpha_composite(im); _CW[(wd, size)] = out
    return _CW[(wd, size)]


def caption(base, t, lines, y=1480):
    """phrase lines with a word-by-word fade/slide (only short phrases, not full captions)"""
    f = F(62, "Bold")
    for words, t0s in lines:
        tot = sum(f.getlength(x + " ") for x in words) - f.getlength(" "); x = 540 - tot / 2
        for wd, ts in zip(words, t0s):
            if t >= ts:
                p = ease_out(min(1, (t - ts) / 0.18)); im = cap_word(wd)
                if p < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * p)))
                base.alpha_composite(im, (int(x - 36), int(y - 100 + 18 * (1 - p))))
            x += f.getlength(wd + " ")
        y += 82


_BW = {}


def big_word(s, col, size=230, maxw=900):
    k = (s, col, size, maxw)
    if k not in _BW:
        f = F(size, "Black"); im = Image.new("RGBA", (int(f.getlength(s)) + 120, int(size * 1.5)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((60, 20), s, font=f, fill=col + (255,)); im = im.crop(im.getbbox())
        fit = min(1.0, maxw / im.width); im = im.resize((int(im.width * fit), int(im.height * fit)), Image.LANCZOS)
        pad = 40; o = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        sh = Image.new("RGBA", o.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (pad + 6, pad + 12), im.split()[3])
        o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); o.alpha_composite(im, (pad, pad)); _BW[k] = o
    return _BW[k]


_GW = {}


def glow_word(s, maxw=840):
    if s in _GW: return _GW[s]
    f = F(300, "Black")
    im = Image.new("RGBA", (int(f.getlength(s)) + 200, 520), (0, 0, 0, 0)); ImageDraw.Draw(im).text((100, 80), s, font=f, fill=CYAN + (255,))
    im = im.crop(im.getbbox()); fit = min(1.0, maxw / im.width)
    im = im.resize((int(im.width * fit), int(im.height * fit)), Image.LANCZOS)
    pad = 90; can = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); can.alpha_composite(im, (pad, pad))
    glow = can.filter(ImageFilter.GaussianBlur(36)); soft = can.filter(ImageFilter.GaussianBlur(4))
    a = np.asarray(soft).astype(np.float32); ca = a.copy(); ca[:, 8:, 0] = a[:, :-8, 0]; ca[:, :-8, 2] = a[:, 8:, 2]
    ca[..., 3] = np.maximum(a[..., 3], np.roll(a[..., 3], 8, 1))
    out = Image.new("RGBA", can.size, (0, 0, 0, 0)); out.alpha_composite(glow); out.alpha_composite(glow)
    out.alpha_composite(Image.fromarray(np.clip(ca, 0, 255).astype(np.uint8))); _GW[s] = out
    return out


# ---------------- 3D cylinder typography ----------------
_GL = {}


def glyph(ch, col, size):
    k = (ch, col, size)
    if k not in _GL:
        f = F(size, "Black"); wd = max(8, int(f.getlength(ch)))
        im = Image.new("RGBA", (wd + 8, int(size * 1.35)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4, size * 1.05), ch, font=f, fill=col + (255,), anchor="ls"); _GL[k] = im
    return _GL[k]


def ring(t, runs, cx, cy, R, ry, spin, size=90, t0=0.0):
    back = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); front = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    if t < t0: return back, front
    grow = spring(min(1.5, (t - t0) / 0.6))
    chars = [(c, col) for s, col in runs for c in s]
    f = F(size, "Black"); widths = [f.getlength(c) + 4 for c, _ in chars]; circ = sum(widths)
    Rr = circ / (2 * math.pi); sx = R / Rr
    th0 = spin * (t - t0) + (1 - grow) * 1.2; acc = 0.0
    for (c, col), wd in zip(chars, widths):
        th = th0 + (acc + wd / 2) / Rr; acc += wd
        if c == " ": continue
        z = math.cos(th); x = cx + R * grow * math.sin(th); y = cy + ry * grow * z
        fs = abs(z) * sx * (0.86 + 0.14 * z)
        if fs < 0.06: continue
        g = glyph(c, col, size)
        gi = g.resize((max(1, int(g.width * fs)), max(1, int(g.height * (0.86 + 0.14 * z)))), Image.BICUBIC)
        if z < 0:
            gi = gi.transpose(Image.FLIP_LEFT_RIGHT); gi.putalpha(gi.split()[3].point(lambda v: int(v * 0.4)))
        tilt = math.degrees(math.atan2(-ry * math.sin(th) * (1 if z >= 0 else -1), R * abs(math.cos(th)) + 1e-3)) * 0.6
        gi = gi.rotate(tilt, Image.BICUBIC, expand=True)
        (front if z >= 0 else back).alpha_composite(gi, (int(x - gi.width / 2), int(y - gi.height / 2)))
    sh = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); sh.putalpha(front.split()[3].point(lambda v: int(v * 0.55)))
    fr2 = sh.filter(ImageFilter.GaussianBlur(10)); fr2.alpha_composite(front)
    return back, fr2


# ---------------- UI cards ----------------
_CC = {}


def comment_card(user, text, avatar=(120, 84, 54)):
    k = (user, text)
    if k in _CC: return _CC[k]
    f1, f2 = F(36, "Bold"), F(38, "Medium")
    w_ = int(max(f1.getlength(user), f2.getlength(text))) + 190; h_ = 140
    c = Image.new("RGBA", (w_ + 80, h_ + 80), (0, 0, 0, 0))
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([40, 54, 40 + w_, 54 + h_], 34, fill=(0, 0, 0, 150))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(c); d.rounded_rectangle([40, 40, 40 + w_, 40 + h_], 34, fill=(255, 255, 255, 255))
    d.ellipse([66, 70, 146, 150], fill=avatar + (255,))
    d.text((106, 110), user[1].upper(), font=F(40, "Black"), fill=WHITE + (255,), anchor="mm")
    d.text((170, 90), user, font=f1, fill=INK + (255,), anchor="lm"); d.text((170, 140), text, font=f2, fill=(60, 60, 66, 255), anchor="lm")
    _CC[k] = c
    return c


def toggle_card(label, on):
    w_, h_ = 520, 130
    c = Image.new("RGBA", (w_ + 80, h_ + 80), (0, 0, 0, 0))
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([40, 54, 40 + w_, 54 + h_], 34, fill=(0, 0, 0, 150))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(c); d.rounded_rectangle([40, 40, 40 + w_, 40 + h_], 34, fill=(255, 255, 255, 255))
    d.text((80, 105), label, font=F(44, "SemiBold"), fill=INK + (255,), anchor="lm")
    tx, ty = 40 + w_ - 190, 40 + 25
    col = tuple(int(205 + (c_ - 205) * on) for c_ in (52, 199, 89))
    d.rounded_rectangle([tx, ty, tx + 150, ty + 80], 40, fill=col + (255,))
    kx = tx + 6 + 70 * on; d.ellipse([kx, ty + 6, kx + 68, ty + 74], fill=WHITE + (255,))
    return c


def pop_in(base, img, cx, cy, t, t0, t1=None):
    if t < t0 or (t1 is not None and t >= t1 + 0.2): return
    s = spring(min(1.5, (t - t0) / 0.5)); a = min(1, (t - t0) / 0.1)
    if t1 is not None and t > t1:
        o = (t - t1) / 0.2; s *= 1 - 0.4 * o; a *= 1 - o
    put(base, img, cx, cy, 0.4 + 0.6 * s, a)


def bez(p0, p1, p2, n=30):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
            for u in np.linspace(0, 1, n)]


def arrow(base, pts, t, t0, t1=None, width=12):
    if t < t0 or (t1 is not None and t >= t1): return
    p = ease_out(min(1, (t - t0) / 0.35)); n = max(2, int(len(pts) * p)); seg = pts[:n]
    lay = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line(seg, fill=RED + (255,), width=width, joint="curve")
    if p >= 1:
        (x1, y1), (x0, y0) = pts[-1], pts[-4]; ang = math.atan2(y1 - y0, x1 - x0)
        for da in (2.6, -2.6):
            d.line([(x1, y1), (x1 + 46 * math.cos(ang + da), y1 + 46 * math.sin(ang + da))], fill=RED + (255,), width=width)
    sh = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); sh.putalpha(lay.split()[3].point(lambda v: int(v * 0.5)))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (3, 6)); base.alpha_composite(lay)


def cursor(base, x, y, click=False):
    ov = Image.new("RGBA", (120, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.polygon([(20, 10), (20, 98), (42, 78), (58, 112), (72, 106), (57, 72), (86, 72)], fill=WHITE + (255,), outline=INK + (255,), width=4)
    if click: ov = ov.resize((102, 119))
    base.alpha_composite(ov, (int(x - 20), int(y - 10)))


_PM = Image.new("L", (300, 300), 0); ImageDraw.Draw(_PM).ellipse([0, 0, 299, 299], fill=255)


def pip_badge(fr, pop=1.0):
    pip = Image.fromarray(fr).crop((190, 330, 890, 1030)).resize((300, 300), Image.BICUBIC)
    badge = Image.new("RGBA", (380, 380), (0, 0, 0, 0))
    sh = Image.new("RGBA", badge.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([40, 54, 340, 354], fill=(0, 0, 0, 160))
    badge.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    badge.paste(pip, (40, 40), _PM); ImageDraw.Draw(badge).ellipse([40, 40, 340, 340], outline=WHITE + (255,), width=7)
    return badge


def phone(content, w_=250, h_=500, rating=None, glow=CYAN):
    b = 14; out = Image.new("RGBA", (w_ + 2 * b + 80, h_ + 2 * b + 80), (0, 0, 0, 0))
    g = Image.new("RGBA", out.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle([40, 40, 40 + w_ + 2 * b, 40 + h_ + 2 * b], 46, outline=glow + (200,), width=8)
    out.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(out); d.rounded_rectangle([40, 40, 40 + w_ + 2 * b, 40 + h_ + 2 * b], 46, fill=(8, 8, 10, 255))
    scr = content.resize((w_, h_), Image.BICUBIC).convert("RGBA")
    m = Image.new("L", (w_, h_), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w_ - 1, h_ - 1], 34, fill=255)
    out.paste(scr, (40 + b, 40 + b), m)
    d.rounded_rectangle([40 + b + w_ / 2 - 34, 40 + b + 10, 40 + b + w_ / 2 + 34, 40 + b + 30], 10, fill=(0, 0, 0, 255))
    if rating is not None:
        f = F(int(w_ * 0.1), "Bold"); y = 40 + b + h_ - 54
        d.rounded_rectangle([40 + b + 14, y, 40 + b + w_ - 14, y + 42], 21, fill=(10, 10, 14, 200))
        col = regret_meter.grad(rating / 10)
        d.rounded_rectangle([40 + b + 28, y + 17, 40 + b + 28 + (w_ - 120) * rating / 10, y + 25], 4, fill=col + (255,))
        d.text((40 + b + w_ - 28, y + 21), f"{rating}/10", font=f, fill=WHITE + (255,), anchor="rm")
    return out


def module_card(title, sub, rating, thumb, active):
    w_, h_ = 680, 270
    c = Image.new("RGBA", (w_ + 100, h_ + 100), (0, 0, 0, 0))
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([50, 66, 50 + w_, 66 + h_], 36, fill=(0, 0, 0, 60 if active else 30))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(c); d.rounded_rectangle([50, 50, 50 + w_, 50 + h_], 36, fill=(255, 255, 255, 255), outline=INK + (255,) if active else (225, 225, 230, 255), width=3)
    if thumb is not None:
        th = thumb.resize((150, 210), Image.BICUBIC); m = Image.new("L", th.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 149, 209], 22, fill=255)
        c.paste(th, (80, 80), m)
    else:
        d.rounded_rectangle([80, 80, 230, 290], 22, fill=(236, 236, 240, 255))
        d.rounded_rectangle([132, 170, 178, 214], 8, fill=(190, 190, 198, 255)); d.arc([138, 140, 172, 186], 180, 360, fill=(190, 190, 198, 255), width=7)
    d.text((265, 118), title, font=F(54, "Black"), fill=INK + (255,), anchor="lm")
    d.text((265, 180), sub, font=F(40, "Medium"), fill=GREY + (255,), anchor="lm")
    if rating:
        col = regret_meter.grad(rating / 10)
        d.rounded_rectangle([265, 225, 520, 275], 25, fill=col + (255,)); d.text((392, 250), f"REGRET {rating}/10", font=F(28, "Bold"), fill=WHITE + (255,), anchor="mm")
    return c


# ---------------- sets ----------------
_SETS = {}


def night_room():
    if "night" in _SETS: return _SETS["night"]
    rng = np.random.default_rng(4)
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    a = np.stack([16 + 0 * xx, 15 + 0 * xx, 18 + 0 * xx], 2) + rng.normal(0, 2.5, (SH, SW, 1))
    a += np.exp(-(((xx - 905) / 330) ** 2 + ((yy - 1030) / 380) ** 2))[..., None] * np.array([120, 78, 36])
    a += np.exp(-(((xx + 60) / 420) ** 2 + ((yy - 700) / 700) ** 2))[..., None] * np.array([16, 34, 64])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle([-40, 140, 330, 1240], fill=(30, 52, 86, 255))
    for i in range(60):
        x, y = rng.uniform(-30, 320), rng.uniform(700, 1230); r = rng.uniform(3, 9)
        c = (255, 200, 120) if rng.random() < 0.7 else (180, 220, 255)
        d.ellipse([x - r, y - r, x + r, y + r], fill=c + (int(rng.uniform(120, 230)),))
    d.rectangle([150, 140, 166, 1240], fill=(12, 12, 16, 255)); d.rectangle([-40, 640, 330, 656], fill=(12, 12, 16, 255))
    d.rectangle([326, 120, 352, 1260], fill=(10, 10, 12, 255))
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(5)))
    g = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([845, 900, 965, 1020], fill=(255, 220, 170, 255))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40))); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(im).rectangle([902, 1020, 908, 1500], fill=(20, 16, 12, 255))
    _SETS["night"] = im.convert("RGB")
    return _SETS["night"]


def desk():
    if "desk" in _SETS: return _SETS["desk"]
    lay = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for y in range(1690, SH):
        k = (y - 1690) / (SH - 1690); d.line([(0, y), (SW, y)], fill=(int(64 - 40 * k), int(42 - 28 * k), int(28 - 20 * k), 255))
    d.line([(0, 1690), (SW, 1690)], fill=(170, 120, 70, 255), width=4)
    d.rounded_rectangle([600, 1590, 900, 1696], 10, fill=(40, 40, 44, 255))
    d.polygon([(560, 1696), (940, 1696), (960, 1712), (540, 1712)], fill=(60, 60, 66, 255))
    _SETS["desk"] = lay
    return lay


def studio():
    if "studio" in _SETS: return _SETS["studio"]
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    r = np.sqrt(((xx - 540) / 800) ** 2 + ((yy - 760) / 1050) ** 2)
    a = np.stack([10 + 10 * (1 - r), 26 + 16 * (1 - r), 30 + 18 * (1 - r)], 2)
    a += 40 * np.exp(-(((xx - 540) / 380) ** 2 + ((yy - 620) / 420) ** 2))[..., None] * np.array([0.35, 0.85, 1.0])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for (x, y, r_, c) in [(150, 520, 60, CYAN), (960, 430, 46, MAG), (90, 980, 40, MAG), (1000, 900, 70, CYAN), (300, 300, 30, CYAN)]:
        d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=c + (90,))
    d.rectangle([-20, 1180, 300, 1200], fill=(40, 70, 72, 160)); d.rectangle([800, 1080, 1100, 1100], fill=(40, 70, 72, 160))
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(30)))
    _SETS["studio"] = im.convert("RGB")
    return _SETS["studio"]


def mic():
    if "mic" in _SETS: return _SETS["mic"]
    lay = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line([(1120, 1960), (930, 1640), (835, 1560)], fill=(22, 22, 26, 255), width=26, joint="curve")
    cap = Image.new("RGBA", (190, 400), (0, 0, 0, 0)); c = ImageDraw.Draw(cap)
    c.rounded_rectangle([20, 10, 170, 390], 75, fill=(34, 34, 38, 255))
    for y in range(40, 220, 14): c.line([(40, y), (150, y)], fill=(58, 58, 64, 255), width=5)
    c.rounded_rectangle([20, 228, 170, 250], 8, fill=(70, 70, 78, 255)); c.line([(46, 30), (46, 370)], fill=(110, 110, 120, 120), width=6)
    lay.alpha_composite(cap.rotate(18, Image.BICUBIC, expand=True), (700, 1260))
    d.ellipse([700, 1420, 900, 1520], outline=(30, 30, 34, 255), width=12)
    sh = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); sh.putalpha(lay.split()[3].point(lambda v: int(v * 0.5)))
    out = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)), (-14, 10)); out.alpha_composite(lay)
    _SETS["mic"] = out
    return out


def ui_bg():
    if "ui" in _SETS: return _SETS["ui"]
    im = Image.new("RGB", (SW, SH), (244, 243, 239)); d = ImageDraw.Draw(im)
    for x in range(0, SW, 54): d.line([(x, 0), (x, SH)], fill=(232, 231, 226), width=2)
    for y in range(0, SH, 54): d.line([(0, y), (SW, y)], fill=(232, 231, 226), width=2)
    _SETS["ui"] = vignette(im, 0.12)
    return _SETS["ui"]


def teal_mono(im):
    l = np.asarray(im.convert("L"), np.float32) / 255
    l = np.clip((l - 0.08) * 1.35, 0, 1) ** 1.1
    lo, hi = np.array([6, 18, 22]), np.array([214, 246, 250])
    return vignette(Image.fromarray((lo + (hi - lo) * l[..., None]).astype(np.uint8)), 0.5)


def meter(im, t, rating, tier, m0, slam):
    fill = min(1, max(0, (t - m0) / (slam - m0)))
    return regret_meter.draw(im, rating, tier, fill, t, (t - slam) if t >= slam else None)


# ---------------- audio ----------------
def pcm(path, ss=None, d=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(d)] if d else []) + \
          ["-i", path, "-f", "s16le", "-ac", "2", "-ar", str(sfx.SR), "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.int16)
    return a[: len(a) // 2 * 2].reshape(-1, 2).astype(np.float32) / 32768


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout)


def sub_hit(d=0.9):
    tt = sfx.t(d); f = 42 + 50 * np.exp(-tt * 12)
    return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / sfx.SR) * 1.8) * np.exp(-tt * 3)


def pop():
    tt = sfx.t(0.07); f = 1100 - 4000 * tt
    return np.sin(2 * np.pi * np.cumsum(f) / sfx.SR) * np.exp(-tt * 50) * 0.6


def metal_swish(d=0.35):
    tt = sfx.t(d); n = sfx.hp_fast(sfx.rng.standard_normal(len(tt)), 3000)
    return n * np.sin(np.pi * tt / d) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * (800 + 2400 * tt / d) * tt)) * 0.6


def tape_stop(x, d=0.35):
    nn = int(d * sfx.SR); r = np.linspace(1, 0.05, nn); pos = np.clip(np.cumsum(r), 0, len(x) - 1).astype(int)
    return x[pos] * np.linspace(1, 0, nn) ** 0.5


def beat(d, bpm=88, seed=9):
    SR = sfx.SR; n = int(d * SR); out = np.zeros(n); bt = 60 / bpm; rng = np.random.default_rng(seed)
    mt = lambda m: 440 * 2 ** ((m - 69) / 12); chords = [[57, 60, 64, 67, 71], [53, 57, 60, 64, 67]]
    def add(x, at, g):
        i = int(at * SR)
        if 0 <= i < n:
            m = min(len(x), n - i); out[i:i + m] += x[:m] * g
    bar = 4 * bt; b = 0
    while b * bar < d:
        t0 = b * bar; tt = sfx.t(bar)
        pad = sum(np.sin(2 * np.pi * mt(m) * tt * (1 + 0.002 * s_)) for m in chords[b % 2] for s_ in (-1, 1)) / 10
        add(pad * np.minimum(tt / 0.4, 1) * np.minimum((bar - tt) / 0.3, 1), t0, 0.5)
        for k in (0, 2.5): add(sfx.kick(0.35, 110, 45), t0 + k * bt, 0.6)
        for k in (1, 3): add(sfx.lp_fast(sfx.snare(0.25), 4000), t0 + k * bt, 0.32)
        for k in range(8): add(sfx.hat(0.04), t0 + k * bt / 2 + (0.03 if k % 2 else 0), 0.1 * rng.uniform(0.6, 1))
        b += 1
    return sfx.lp_fast(out, 6000)


def clip_audio(fxb, clip_path, ramp, gain=0.45):
    SR = sfx.SR; ca = pcm(clip_path)
    for a, b, c0, c1 in ramp:
        i0, i1 = int(a * SR), int(b * SR)
        src = (c0 + (c1 - c0) * (np.arange(i1 - i0) / (i1 - i0))) * SR
        fxb.add(ca[np.clip(src.astype(int), 0, len(ca) - 1)], a, gain)


def mixdown(path, total, fxb, vob, mus, fx_g=0.55, mus_g=0.27, fade_out=0.5):
    SR = sfx.SR; N = int(total * SR); fx_ = fxb.buf[:N]; vo = vob.buf[:N]; mus = mus[:N]
    env = np.convolve(np.abs(vo).max(1), np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
    duck = 1 - 0.5 * np.clip(env / (env.max() + 1e-9) * 4, 0, 1)
    fx_ = fx_ / (np.abs(fx_).max() + 1e-9); mus = mus / (np.abs(mus).max() + 1e-9)
    mix = (fx_ * fx_g + np.stack([mus, mus], 1) * mus_g) * duck[:, None] + vo / (np.abs(vo).max() + 1e-9) * 0.95
    mix = np.tanh(mix * 1.2) / np.tanh(1.2)
    fade = np.ones(N); fade[-int(fade_out * SR):] = np.linspace(1, 0, int(fade_out * SR))
    open(path, "wb").write((mix * fade[:, None] * 32767 * 0.92).astype(np.int16).tobytes())


def render(frame_fn, audio_fn, total, out):
    raw = out + ".raw"; audio_fn(raw)
    n = int(total * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}", "-r", str(FPS),
                          "-i", "-", "-f", "s16le", "-ar", str(sfx.SR), "-ac", "2", "-i", raw,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out],
                         stdin=subprocess.PIPE)
    for fi in range(n):
        p.stdin.write(frame_fn(fi / FPS).tobytes())
    p.stdin.close(); p.wait(); os.remove(raw)


def preview(frame_fn, ts, out):
    ims = [frame_fn(x).resize((270, 480)) for x in ts]
    s = Image.new("RGB", (280 * len(ims), 480), "gray")
    for i, x in enumerate(ims): s.paste(x, (i * 280, 0))
    s.save(out)

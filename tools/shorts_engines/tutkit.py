"""'Step-by-step tutorial reel' style engine (from reference DaVvo7rM8W1), config-driven, no new generations needed.
White-room Paper Bag in the lower half, ink sans + red serif-italic headlines, fan of past Shorts bursting behind him
on a snap, floating rounded clip cards with Step labels + red chips, cursor clicks with highlight rings, iOS toggles,
card -> full-screen expansion for the fail, purple film flash on cuts, punch-ins, regret meter, Follow-button CTA."""
import math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops
import sfx
import kit as K
from fx import ease_out, ease_in, overshoot, logo
from short_v4 import radial_blur, shockwave, bloom, grain, vignette
from short_v3 import zoom, rgb, flash, bonk

SW, SH, FPS = 1080, 1920, 30
INK = (17, 17, 20); RED = (235, 28, 36); WHITE = (255, 255, 255)
DY = 620
CARD = (90, 230, 990, 930)
HERE = K.HERE

# ---------------- type ----------------
_F = {}


def font(kind, size):
    k = (kind, size)
    if k not in _F:
        if kind == "serif":
            f = ImageFont.truetype(f"{HERE}/fonts/PlayfairDisplay-Italic.ttf", size); f.set_variation_by_name("Bold Italic")
        else:
            f = ImageFont.truetype(f"{HERE}/fonts/Inter.ttf", size); f.set_variation_by_name({"sans": "Black", "caps": "Bold", "semi": "SemiBold"}[kind])
        _F[k] = f
    return _F[k]


STY = {"sans": ("sans", 84, INK, 0), "serif": ("serif", 92, RED, 0), "caps": ("caps", 38, INK, 8), "big": ("serif", 190, RED, 0),
       "sansW": ("sans", 96, WHITE, 0)}
_T = {}


def timg(s, style):
    k = (s, style)
    if k in _T: return _T[k]
    kind, size, col, track = STY[style]; f = font(kind, size)
    W = int(sum(f.getlength(c) for c in s) + track * len(s)) + 80
    im = Image.new("RGBA", (W, int(size * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 40
    for c in s:
        d.text((x, size * 1.15), c, font=f, fill=col + (255,), anchor="ls"); x += f.getlength(c) + track
    im = im.crop((0, 0, W, int(size * 1.6)))
    bb = im.getbbox(); im = im.crop((bb[0], 0, bb[2], im.height))
    _T[k] = im
    return im


def put(base, img, cx, cy, s=1.0, a=1.0):
    if a <= 0.01 or s <= 0.02: return
    if abs(s - 1) > 0.01: img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BICUBIC)
    if a < 0.99: img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v * a)))
    base.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def pop(t, t0, d=0.3):
    if t < t0: return 0, 0
    p = min(1, (t - t0) / d)
    return 0.6 + 0.4 * overshoot(p), min(1, p * 3)


def lines(base, t, spec):
    """spec: [(y, [(text, style, t0), ...]), ...] each line centred, each part pops at its own time"""
    for y, parts in spec:
        ims = [timg(s, st) for s, st, _ in parts]; gap = 24
        x = 540 - (sum(i.width for i in ims) + gap * (len(ims) - 1)) / 2
        for im, (_, _, t0) in zip(ims, parts):
            sc, a = pop(t, t0); put(base, im, x + im.width / 2, y, sc, a); x += im.width + gap


# ---------------- plates ----------------
class Plate:
    """a reaction clip as a (shifted) white-room plate; optional judge score on the scorecard page"""

    def __init__(self, file, ss, score=None, mask=None):
        self.st = K.Stream(f"{K.LIB}/{file}", ss); self.ss = ss; self.score = score
        self.M = np.load(f"{K.SC}/sdraft/{mask}.npy") if mask else None

    def raw(self, lt):
        fr = self.st.get(lt)
        if self.score is not None:
            fr = K.put_score(fr, int(round((self.ss + lt) * FPS)), self.score)
        return fr

    def shifted(self, lt):
        fr = self.raw(lt)
        return Image.fromarray(shift(fr)), fr

    def matte(self, lt, fr):
        j = int(np.clip(round((self.ss + lt) * FPS), 0, len(self.M) - 1))
        m = np.median(self.M[max(0, j - 1): j + 2].astype(np.float32), 0) / 255
        m = np.clip((m - 0.35) / 0.3, 0, 1)
        f16 = fr.astype(np.int16); brown = ((f16[..., 0] - f16[..., 2]) > 38) & (f16[..., 0] > 90)
        rows = np.where(brown.sum(1) > 120)[0]
        if len(rows): m[: max(0, rows[0] // 2 - 2)] = 0
        full = Image.fromarray((m * 255).astype(np.uint8)).resize((SW, SH), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.6))
        out = Image.new("L", (SW, SH), 0); out.paste(full.crop((0, 0, SW, SH - DY)), (0, DY))
        return out


def wall_profile(fr):
    Lc = fr[230:250, :170].reshape(-1, 3).astype(np.float32).mean(0); Rc = fr[230:250, -170:].reshape(-1, 3).astype(np.float32).mean(0)
    u = np.linspace(0, 1, SW)[:, None]
    return Lc[None] * (1 - u) + Rc[None] * u


def shift(fr):
    """push the plate down by DY and extend the frame's own top edge upward (smoothed sideways) -> continuous wall"""
    from scipy.ndimage import gaussian_filter1d
    top = gaussian_filter1d(fr[:12].astype(np.float32).mean(0), 45, axis=0)
    out = np.empty((SH, SW, 3), np.float32); out[DY:] = fr[: SH - DY]
    fade = np.linspace(1.03, 1.0, DY)[:, None, None]
    out[:DY] = top[None] * fade
    blend = np.linspace(1, 0, 40)[:, None, None]                   # soften the join over 40 rows
    out[DY:DY + 40] = out[DY:DY + 40] * (1 - blend) + top[None] * blend
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------- UI ----------------
def rounded_mask(w_, h_, r):
    m = Image.new("L", (w_, h_), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w_ - 1, h_ - 1], r, fill=255); return m


_SHD = {}


def card(base, content, x, y, r=40, s=1.0, a=1.0, border=True):
    if a <= 0.01: return
    if abs(s - 1) > 0.005:
        cx, cy = x + content.width / 2, y + content.height / 2
        content = content.resize((max(2, int(content.width * s)), max(2, int(content.height * s))), Image.BICUBIC)
        x, y = cx - content.width / 2, cy - content.height / 2; r = int(r * s)
    w_, h_ = content.size; c = content.convert("RGBA"); m = rounded_mask(w_, h_, max(1, r))
    if border: ImageDraw.Draw(c).rounded_rectangle([1, 1, w_ - 2, h_ - 2], r, outline=(255, 255, 255, 150), width=3)
    c.putalpha(Image.fromarray((np.minimum(np.asarray(c.split()[3]), np.asarray(m)).astype(np.float32) * a).astype(np.uint8)))
    k = (w_, h_, r)
    if k not in _SHD:
        pad = 108; sh = Image.new("RGBA", (w_ + 2 * pad, h_ + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([pad, pad, pad + w_, pad + h_], r, fill=(0, 0, 0, 97)); _SHD[k] = (sh.filter(ImageFilter.GaussianBlur(36)), pad)
    sh, pad = _SHD[k]
    if a < 0.99: sh = sh.copy(); sh.putalpha(sh.split()[3].point(lambda v: int(v * a)))
    base.alpha_composite(sh, (int(x - pad), int(y - pad + 22))); base.alpha_composite(c, (int(x), int(y)))


def cursor(base, x, y, click_dt=None, a=1.0):
    ov = Image.new("RGBA", (120, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.polygon([(20, 10), (20, 98), (42, 78), (58, 112), (72, 106), (57, 72), (86, 72)], fill=(255, 255, 255, int(255 * a)), outline=(0, 0, 0, int(255 * a)), width=4)
    if click_dt is not None and 0 <= click_dt < 0.45:
        q = click_dt / 0.45; r = 14 + 46 * ease_out(q); g = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([100 - r, 100 - r, 100 + r, 100 + r], outline=(255, 255, 255, int(230 * (1 - q))), width=6)
        base.alpha_composite(g, (int(x - 100), int(y - 100)))
    if click_dt is not None and 0 <= click_dt < 0.12: ov = ov.resize((102, 119))
    base.alpha_composite(ov, (int(x - 20), int(y - 10)))


def toggle(base, label, cx, cy, on, a, s=1.0):
    w_ = int(max(560, font("semi", 50).getlength(label) + 44 + 44 + 150 + 36)); h_ = 132
    c = Image.new("RGBA", (w_, h_), (255, 255, 255, 255)); d = ImageDraw.Draw(c)
    d.text((44, h_ / 2), label, font=font("semi", 50), fill=INK + (255,), anchor="lm")
    tw, th = 150, 84; tx, ty = w_ - 44 - tw, (h_ - th) // 2
    col = (int(200 + (52 - 200) * on), int(200 + (199 - 200) * on), int(200 + (89 - 200) * on))
    d.rounded_rectangle([tx, ty, tx + tw, ty + th], th // 2, fill=col + (255,))
    kx = tx + 6 + (tw - th) * on; d.ellipse([kx, ty + 6, kx + th - 12, ty + th - 6], fill=(255, 255, 255, 255))
    card(base, c, cx - w_ / 2, cy - h_ / 2, r=40, s=s, a=a, border=False)
    return (tx + tw / 2 + cx - w_ / 2, cy)


def step_label(base, t, label, chip, t0, chip_t, dark=False):
    col = "sansW" if dark else None
    im = timg(label, "serif") if not dark else timg(label, "serif")
    sc, a = pop(t, t0); put(base, im, 90 + im.width / 2, 140, sc, a)
    sc, a = pop(t, chip_t, 0.28)
    if a:
        f = font("caps", 34); tw = sum(f.getlength(c) + 5 for c in chip)
        pill = Image.new("RGBA", (int(tw + 56), 70), (0, 0, 0, 0)); d = ImageDraw.Draw(pill)
        d.rounded_rectangle([0, 0, pill.width - 1, 69], 35, fill=RED + (255,)); x = 28
        for c in chip: d.text((x, 35), c, font=f, fill=WHITE + (255,), anchor="lm"); x += f.getlength(c) + 5
        put(base, pill, 990 - pill.width / 2, 145, sc, a)


def comment_cta(base, t, t0, regret_t):
    """sign-draft CTA: COMMENT THE WORD / Regret + comment box typing 'regret' + send click"""
    sc, a = pop(t, t0 + 0.05); put(base, timg("COMMENT THE WORD", "caps"), 540, 300, sc, a)
    sc, a = pop(t, regret_t - 0.05, 0.4); put(base, timg("Regret", "big"), 540, 450, sc, a)
    if t < t0 + 0.1: return
    q = overshoot(min(1, (t - t0 - 0.1) / 0.4)); w_, h_ = 860, 140
    c = Image.new("RGBA", (w_, h_), (255, 255, 255, 255)); d = ImageDraw.Draw(c)
    d.ellipse([28, 30, 108, 110], fill=(196, 160, 112, 255))
    n = int(np.clip((t - (regret_t - 0.1)) / 0.07, 0, 6)); typed = "regret"[:n]; f = font("semi", 50)
    d.text((140, h_ / 2), typed if n else "Add a comment...", font=f, fill=(INK if n else (160, 160, 168)) + (255,), anchor="lm")
    if int(t * 2.5) % 2 == 0 or 0 < n < 6:
        x = 140 + (f.getlength(typed) if n else 0) + 4; d.line([(x, 45), (x, 95)], fill=INK + (255,), width=4)
    sent = regret_t + 0.75
    d.ellipse([w_ - 118, 26, w_ - 30, 114], fill=(RED if n == 6 else (210, 210, 214)) + (255,))
    d.polygon([(w_ - 92, 50), (w_ - 52, 70), (w_ - 92, 90), (w_ - 84, 70)], fill=(255, 255, 255, 255))
    card(base, c, 540 - w_ / 2, 610 + 60 * (1 - q), r=70, a=min(1, (t - t0) * 4), border=False)
    if sent - 0.5 < t < sent + 0.6:
        p = ease_out(min(1, (t - (sent - 0.5)) / 0.45)); cursor(base, 860 + (540 + w_ / 2 - 74 - 860) * p, 1000 + (680 - 1000) * p, t - sent if t >= sent else None)


def follow_card(base, t, t0, click_t):
    if t < t0: return
    q = overshoot(min(1, (t - t0) / 0.4)); w_, h_ = 860, 170
    c = Image.new("RGBA", (w_, h_), (255, 255, 255, 255)); d = ImageDraw.Draw(c)
    d.ellipse([28, 25, 148, 145], fill=INK + (255,))
    lg = Image.open(f"{HERE}/logo_word_white.png"); lg = lg.resize((96, int(lg.height * 96 / lg.width)))
    c.alpha_composite(lg, (88 - 48, 85 - lg.height // 2))
    d.text((176, 66), "instant regrets", font=font("semi", 46), fill=INK + (255,), anchor="lm")
    d.text((176, 116), "fails, rated", font=font("caps", 32), fill=(130, 130, 138, 255), anchor="lm")
    done = t >= click_t
    bx = (w_ - 250, 47, w_ - 30, 123)
    d.rounded_rectangle(bx, 38, fill=(225, 225, 230, 255) if done else RED + (255,))
    d.text(((bx[0] + bx[2]) / 2, 85), "Following" if done else "Follow", font=font("semi", 38), fill=INK + (255,) if done else WHITE + (255,), anchor="mm")
    card(base, c, 540 - w_ / 2, 610 + 60 * (1 - q), r=60, a=min(1, (t - t0) * 4), border=False)
    if t > click_t - 0.6 and t < click_t + 0.6:
        p = ease_out(min(1, (t - (click_t - 0.6)) / 0.5))
        cursor(base, 880 + (w_ / 2 + 540 - 140 - 880) * p, 1050 + (695 - 1050) * p, t - click_t if t >= click_t else None)


# ---------------- film flash ----------------
def film_flash(im, t, cuts):
    for c in cuts:
        dt = t - c
        if -0.12 <= dt <= 0.2:
            k = 1 - abs(dt) / (0.12 if dt < 0 else 0.2)
            a = np.asarray(im, np.float32); yy = np.linspace(0, 1, SH)[:, None, None]
            leak = np.array([200, 70, 255], np.float32) * (0.6 + 0.4 * yy) + np.array([255, 120, 90], np.float32) * (1 - yy) * 0.6
            a = 255 - (255 - a) * (1 - leak / 255 * 0.85 * k)
            im = zoom(rgb(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 18 * k), 1 + 0.06 * k)
    return im


# ---------------- audio ----------------
def lofi(d, bpm=84, seed=3):
    SR = sfx.SR; n = int(d * SR); out = np.zeros(n); beat = 60 / bpm; bar = beat * 4; rng = np.random.default_rng(seed)
    mt = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [([53, 57, 60, 64], 41), ([52, 55, 59, 62], 40), ([50, 53, 57, 60], 38), ([48, 52, 55, 59], 36)]
    def add(x, at, g):
        i = int(at * SR)
        if i >= n: return
        m = min(len(x), n - i); out[i:i + m] += x[:m] * g
    def keys(f, dur):
        tt = sfx.t(dur)
        x = sum(h * np.sin(2 * np.pi * f * k * tt * (1 + 0.0015 * dt)) for k, h in [(1, 1), (2, 0.28), (3, 0.08)] for dt in (-1, 1)) / 2
        return x * np.minimum(tt / 0.012, 1) * np.exp(-tt * 1.1) * (1 + 0.12 * np.sin(2 * np.pi * 4.2 * tt))
    b = 0; t = 0.0
    while t < d:
        ch, root = prog[b % 4]
        for j, m in enumerate(ch):
            add(keys(mt(m), bar + 0.4), t + j * 0.018, 0.16); add(keys(mt(m), beat * 1.4), t + beat * 2.5 + j * 0.012, 0.07)
        tt = sfx.t(beat * 1.5); bs = np.tanh(np.sin(2 * np.pi * mt(root - 12) * tt) * 1.5) * np.exp(-tt * 1.4)
        add(bs, t, 0.32); add(bs, t + beat * 2.5, 0.22)
        for k in (0, 2.5): add(sfx.kick(0.35, 110, 45), t + k * beat, 0.42)
        for k in (1, 3): add(sfx.lp_fast(sfx.snare(0.25), 3500), t + k * beat + 0.02, 0.2)
        for k in range(8): add(sfx.hat(0.05), t + (k // 2 + 0.58) * beat if k % 2 else t + k / 2 * beat, 0.09 * rng.uniform(0.6, 1))
        t += bar; b += 1
    crackle = np.zeros(n); idx = rng.integers(0, n, int(d * 25)); crackle[idx] = rng.uniform(-1, 1, len(idx))
    return sfx.lp_fast(out, 5200) + sfx.hp_fast(crackle, 1500) * 0.25 + sfx.lp_fast(rng.standard_normal(n), 3000) * 0.006


def snap():
    tt = sfx.t(0.12); n = sfx.hp_fast(sfx.rng.standard_normal(len(tt)), 1800) * np.exp(-tt * 90)
    return np.tanh((n * 1.4 + np.sin(2 * np.pi * 1150 * tt) * np.exp(-tt * 120) * 0.5) * 1.6)


def blip(f0=950, f1=620, d=0.08):
    tt = sfx.t(d); f = f0 + (f1 - f0) * tt / d
    return np.sin(2 * np.pi * np.cumsum(f) / sfx.SR) * np.exp(-tt * 45) * 0.6


def tap():
    tt = sfx.t(0.02); return sfx.hp_fast(sfx.rng.standard_normal(len(tt)), 2500) * np.exp(-tt * 260) * 0.5


# ---------------- the short ----------------
FAN = ["teeth_4", "atv_4", "knicks_4", "doorbell_4", "dog_4", "piggyback_4", "ladder_4", "prank_4"]
_COV = None


class Tut:
    def __init__(self, c):
        self.c = c; self.clip = c["clip"]; self.T = c["total"]
        self.hook_plate = Plate(*c["hook"]["react"])
        for s in c["segs"]:
            s["plate"] = Plate(*s["react"]) if "react" in s else None
        self.cuts = [s["t0"] for s in c["segs"] if not s.get("nocut")]
        self._bg = None

    # --- sources
    def lift(self, im):
        g = self.c.get("lift")
        if not g: return im
        a = np.asarray(im, np.float32) / 255
        return Image.fromarray((np.clip(a ** g[0] * g[1], 0, 1) * 255).astype(np.uint8))

    def clipfull(self, t):
        return self.lift(self.clip.full(K.ramp_t(self.c["ramp"], t), sat=0.95))

    def card_img(self, t, w_, h_, e=0.0):
        """card shows the clip's full width; e->1 morphs the crop into the 9:16 full-screen cover crop"""
        cl = self.clip; ct = K.ramp_t(self.c["ramp"], t)
        im = Image.fromarray(K.moody(cl.raw(ct), 0.95))
        W, H = cl.w, cl.h; A0 = (CARD[2] - CARD[0]) / (CARD[3] - CARD[1])
        h0 = min(H, W / A0); cy = self.c.get("card_cy", 0.5) * H
        y0 = float(np.clip(cy - h0 / 2, 0, H - h0)); R0 = (0, y0, W, y0 + h0)
        if W / H > SW / SH:
            cw = H * SW / SH; x0 = (W - cw) * cl.crop_x; R1 = (x0, 0, x0 + cw, H)
        else:
            ch = W * SH / SW; R1 = (0, (H - ch) / 2, W, (H + ch) / 2)
        R = tuple(a * (1 - e) + b * e for a, b in zip(R0, R1))
        return self.lift(im.crop(tuple(int(v) for v in R)).resize((int(w_), int(h_)), Image.BICUBIC))

    def seg(self, t):
        for s in self.c["segs"]:
            if s["t0"] <= t < s["t1"]: return s
        return self.c["segs"][-1]

    # --- hook
    def hook_bg(self, fr):
        if self._bg is None:
            C = wall_profile(fr).mean(0); yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
            r = np.sqrt(((xx - 540) / 620) ** 2 + ((yy - 820) / 760) ** 2)
            self._bg = Image.fromarray(np.clip(C[None, None] * ((1.03 - 0.09 * (yy / SH) ** 1.3) * (1 - 0.07 * np.clip(r - 0.6, 0, None)))[..., None]
                                               + 10 * np.exp(-r ** 2 * 1.6)[..., None], 0, 255).astype(np.uint8))
        return self._bg

    def fan(self, base, t):
        global _COV
        if _COV is None: _COV = [Image.open(f"{K.COV}/{n}.jpg").convert("RGB").resize((300, 533), Image.LANCZOS) for n in FAN]
        p0 = 0.12
        if t < p0: return
        p = min(1, (t - p0) / 0.55); q = overshoot(p); drift = 5 * math.sin((t - p0) * 0.9) + 4 * (t - p0)
        c0, c1 = self.c["hook"]["fan_clip"]
        for i, a0 in enumerate([-64, 64, -48, 48, -32, 32, -16, 16, 0]):
            a = a0 * q + (drift if a0 else 0); rad = math.radians(a)
            x = 540 + (540 + 780 * math.sin(rad) * q - 540) * q; y = 1150 + (1470 - 780 * math.cos(rad) * q - 1150) * q
            depth = 1 - 0.18 * abs(a0) / 64
            if a0 == 0:
                ct = c0 + ((t - p0) * 0.7) % max(0.3, c1 - c0)
                im = self.clip.window(ct, 360, 640); sc = 1.0
            else:
                im = ImageEnhance.Brightness(_COV[i % len(_COV)]).enhance(0.8 + 0.2 * depth); sc = depth
                if abs(a0) >= 32: im = im.filter(ImageFilter.GaussianBlur(1.0 + 2.0 * (abs(a0) - 32) / 32))
            layer = Image.new("RGBA", (im.width + 160, im.height + 160), (0, 0, 0, 0)); card(layer, im, 80, 80, r=30)
            layer = layer.resize((int(layer.width * sc * (0.3 + 0.7 * q)), int(layer.height * sc * (0.3 + 0.7 * q))), Image.BICUBIC).rotate(-a, Image.BICUBIC, expand=True)
            if q < 1: layer.putalpha(layer.split()[3].point(lambda v: int(v * min(1, p * 2))))
            base.alpha_composite(layer, (int(x - layer.width / 2), int(y - layer.height / 2)))

    def hook(self, t):
        h = self.c["hook"]; pl = self.hook_plate
        b, fr = pl.shifted(t); m = pl.matte(t, fr)
        base = self.hook_bg(fr).convert("RGBA")
        self.fan(base, t)
        sh = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        sh.putalpha(ImageChops.offset(m, 18, 26).filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.32))); base.alpha_composite(sh)
        fg = b.convert("RGBA"); fg.putalpha(m); base.alpha_composite(fg)
        lines(base, t, h["lines"])
        if t < 0.3:
            q = t / 0.3; g = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); r = 60 + 600 * ease_out(q)
            ImageDraw.Draw(g).ellipse([540 - r, 1150 - r, 540 + r, 1150 + r], outline=(255, 255, 255, int(255 * (1 - q))), width=10); base.alpha_composite(g)
        return bloom(base.convert("RGB"), 0.12)

    # --- segments
    def talk(self, s, t):
        b, fr = s["plate"].shifted(t - s["t0"]); base = b.convert("RGBA")
        lines(base, t, s.get("lines", []))
        if "toggle" in s:
            lab, tp, tc, frm = s["toggle"]
            if t >= tp:
                on = float(np.clip((t - tc) / 0.2, 0, 1)); on = on if frm == 0 else 1 - on
                sc, a = pop(t, tp); kx, ky = toggle(base, lab, 540, s.get("toggle_y", 560), on, a, sc)
                if t > tc - 0.55 and t < tc + 0.7:
                    p = ease_out(min(1, (t - (tc - 0.55)) / 0.5)); cursor(base, 880 + (kx - 880) * p, 1250 + (ky - 1250) * p, t - tc if t >= tc else None)
        if s.get("follow"):
            follow_card(base, t, s["t0"] + 0.1, s["follow"])
        if s.get("comment"):
            comment_cta(base, t, s["t0"], s["comment"])
        im = base.convert("RGB")
        if "meter" in s:
            rating, tier, m0, slam = s["meter"]
            if t >= m0: im = K.meter(im, t, rating, tier, m0, slam)
        if s.get("logo"):
            im = logo(im, "word", 430, (540, 135), alpha=min(1, max(0, t - s["t0"]) * 4), color="black")
        return im

    def card_seg(self, s, t):
        b, fr = s["plate"].shifted(t - s["t0"]); base = b.convert("RGBA")
        q = overshoot(min(1, max(0, t - s["t0"] - 0.05) / 0.4)); a = min(1, max(0, t - s["t0"] - 0.05) * 3); dy = 80 * (1 - ease_out(min(1, max(0, t - s["t0"]) / 0.4)))
        exp = s.get("expand")
        w_, h_ = CARD[2] - CARD[0], CARD[3] - CARD[1]
        if exp and t >= exp[0]:
            e = ease_in(min(1, (t - exp[0]) / (exp[1] - exp[0])))
            x0 = CARD[0] * (1 - e); y0 = CARD[1] * (1 - e); x1 = CARD[2] + (SW - CARD[2]) * e; y1 = CARD[3] + (SH - CARD[3]) * e
            if e < 1:
                card(base, self.card_img(t, x1 - x0, y1 - y0, e), x0, y0, r=int(40 * (1 - e)))
                return base.convert("RGB")
            full = self.clipfull(t).convert("RGBA")
            if "toggle_full" in s:
                lab, tp, tc = s["toggle_full"]
                if t >= tp:
                    on = float(np.clip((t - tc) / 0.18, 0, 1)); sc, a2 = pop(t, tp); kx, ky = toggle(full, lab, 540, 330, on, a2, sc)
                    if t > tc - 0.4 and t < tc + 0.6:
                        p = ease_out(min(1, (t - (tc - 0.4)) / 0.35)); cursor(full, 900 + (kx - 900) * p, 620 + (ky - 620) * p, t - tc if t >= tc else None)
            return self.impact_fx(full.convert("RGB"), t)
        card(base, self.card_img(t, w_, h_), CARD[0], CARD[1] + dy, s=0.9 + 0.1 * q, a=a)
        lab, lt0 = s["label"]; chip, ct0 = s["chip"]
        step_label(base, t, lab, chip, lt0, ct0)
        if "click" in s:
            ck, sx, sy, rw, rh = s["click"]
            if t > ck - 0.9:
                p = ease_out(min(1, (t - (ck - 0.9)) / 0.8))
                if t >= ck:
                    g = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); k = min(1, (t - ck) / 0.3)
                    ImageDraw.Draw(g).rounded_rectangle([sx - rw / 2, sy - rh / 2, sx + rw / 2, sy + rh / 2], 30, outline=RED + (int(255 * k),), width=8); base.alpha_composite(g)
                cursor(base, 900 + (sx + 30 - 900) * p, 1150 + (sy + 20 - 1150) * p, t - ck if t >= ck else None)
        return base.convert("RGB")

    def full_react(self, s, t):
        fr = s["plate"].raw(t - s["t0"]); im = Image.fromarray(fr)
        if t - s["t0"] < 0.12: im = radial_blur(im, 0.08 * (1 - (t - s["t0"]) / 0.12))
        return im

    def impact_fx(self, im, t):
        I = self.c["impact"]
        if t < I: return ImageEnhance.Color(im).enhance(1.12)
        di = t - I; k = max(0, 1 - di / 0.6); cx, cy = self.c.get("impact_xy", (540, 1150))
        im = shockwave(im, cx, cy, 120 + 1400 * ease_out(min(1, di / 0.6))); im = radial_blur(im, 0.07 * k, cx, cy)
        im = flash(im, 0.3 * max(0, 1 - di / 0.15)); sh = int(22 * k * math.sin(di * 70))
        return bloom(zoom(im, 1.06, dx=sh, dy=-sh), 0.35 * k)

    def frame(self, t):
        if t < self.c["hook"]["t1"]:
            im = self.hook(t)
        else:
            s = self.seg(t)
            im = {"talk": self.talk, "card": self.card_seg, "full": self.full_react}[s["kind"]](s, t)
        s_ = 1.0 + 0.025 * ((t - max([0] + [c for c in self.cuts if c <= t])) / 4)
        for pt in self.c.get("punch", []):
            if 0 <= t - pt < 0.6: s_ += 0.07 * (1 - ease_out((t - pt) / 0.6))
        im = zoom(im, s_)
        im = film_flash(im, t, [c for c in self.cuts if c > 0.5])
        if t > self.T - 0.35: im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), (t - (self.T - 0.35)) / 0.35 * 0.0)
        return grain(im, t)

    # --- audio
    def audio(self, path):
        c = self.c; T = self.T; SR = sfx.SR; fxb = sfx.Mix(T); vob = sfx.Mix(T)
        bed = lofi(T + 1); I = c["impact"]; stop0 = I - 0.35; mus = np.zeros(int((T + 1) * SR))
        mus[: int(stop0 * SR)] = bed[: int(stop0 * SR)]
        ts = K.tape_stop(bed[int(stop0 * SR):]); mus[int(stop0 * SR): int(stop0 * SR) + len(ts)] = ts
        back = c.get("music_back", I + 1.4); rest = bed[int(back * SR):]; mus[int(back * SR): int(back * SR) + len(rest)] = rest[: len(mus) - int(back * SR)]
        mus[int(back * SR): int(back * SR) + int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
        fxb.add(snap(), 0.1, 0.9); fxb.add(sfx.whoosh(0.45), 0.08, 0.5); fxb.add(sfx.kick(0.4, 120, 40), 0.12, 0.5)
        for k in range(8): fxb.add(blip(1200 - k * 60, 800), 0.16 + k * 0.045, 0.12, pan=(k % 2 * 2 - 1) * 0.5)
        for ct in self.cuts:
            if ct > 0.5: fxb.add(sfx.whoosh(0.3), ct - 0.18, 0.45); fxb.add(sfx.glitch(0.12), ct - 0.02, 0.12)
        pops = [p[2] for _, ps in c["hook"]["lines"] for p in ps]
        for s in c["segs"]:
            pops += [p[2] for _, ps in s.get("lines", []) for p in ps]
            if "label" in s: pops += [s["label"][1], s["chip"][1]]
            if "click" in s: fxb.add(sfx.tick(), s["click"][0], 0.5); fxb.add(tap(), s["click"][0], 0.6)
            if "toggle" in s: fxb.add(sfx.tick(), s["toggle"][2], 0.5); fxb.add(tap(), s["toggle"][2], 0.6); pops.append(s["toggle"][1])
            if "toggle_full" in s: fxb.add(sfx.tick(), s["toggle_full"][2], 0.5); pops.append(s["toggle_full"][1])
            if s.get("follow"): fxb.add(sfx.tick(), s["follow"], 0.7); fxb.add(tap(), s["follow"], 0.6)
            if s.get("comment"):
                for i in range(6): fxb.add(tap(), s["comment"] - 0.1 + i * 0.07, 0.45)
                fxb.add(sfx.tick(), s["comment"] + 0.75, 0.6); pops.append(s["comment"] - 0.05)
            if "meter" in s:
                r, _, m0, slam = s["meter"]
                for k in range(1, r + 1): fxb.add(sfx.tick(), m0 + (slam - m0) * k / r, 0.3)
                fxb.add(sfx.braam(1.2, 49), slam, 0.35); fxb.add(sfx.kick(), slam, 0.5)
            if s.get("react_audio", 0) and s["plate"]:
                fxb.add(K.pcm(f"{K.LIB}/{s['react'][0]}", s["react"][1], s["t1"] - s["t0"]), s["t0"], s["react_audio"])
        for p in pops: fxb.add(blip(), p, 0.3)
        fxb.add(sfx.riser(1.0), I - 1.0, 0.3); fxb.add(bonk(), I, 0.7); fxb.add(sfx.boom(1.4), I, 0.6); fxb.add(sfx.kick(0.5, 120, 38), I, 0.7)
        K.clip_audio(fxb, self.clip.path, c["ramp"], 0.45)
        for v, at in c["vo"]: vob.add(K.pcm(v), at, 1.0)
        K.mixdown(path, T, fxb, vob, mus, fx_g=0.6, mus_g=0.3, fade_out=0.35)

    def render(self, out):
        K.render(self.frame, self.audio, self.T, out)

    def preview(self, ts, out):
        K.preview(self.frame, ts, out)

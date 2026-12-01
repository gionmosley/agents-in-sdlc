"""Instant Regrets x 'step-by-step tutorial' reel style (rough draft).
Paper Bag as the talking head (lower half), floating rounded UI cards up top, serif-italic accents,
fan of past Shorts bursting behind him on a snap, film-flash transitions, UI micro-interactions,
lofi bed + clicks/pops. No word-by-word captions (only headline callouts)."""
import math, os, sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops
import sfx
from fx import ease_out, ease_in, overshoot, logo
from short_v4 import radial_blur, shockwave, bloom, grain, vignette
from short_v3 import zoom, rgb, flash, slide_whistle
import regret_meter

HERE = os.path.dirname(os.path.abspath(__file__))
SC = os.path.dirname(HERE)
SW, SH, FPS = 1080, 1920, 30
LIB = "/home/user/agents-in-sdlc/deliverables/reaction_library"
COV = "/home/user/agents-in-sdlc/deliverables/shorts_thumbnails"
CLIP = f"{SC}/uploads/clipI.mp4"
VO = [f"{HERE}/vo/s/s{k}_tight.wav" for k in range(1, 7)]
WORDS = {int(k): v for k, v in json.load(open(f"{SC}/sdraft/vo_words.json")).items()}
INK = (17, 17, 20); RED = (235, 28, 36); WHITE = (255, 255, 255)
DY = 620                          # Paper Bag pushed into the lower half
CARD = (90, 230, 990, 930)        # floating media card rect

# ---------------- timeline ----------------
T_HOOK, T_INTRO, T_S1, T_S2, T_S3, T_CTA, TOTAL = 0.0, 3.45, 7.3, 11.0, 15.95, 20.6, 24.2
VO_AT = [0.3, 3.55, 7.45, 11.1, 16.1, 20.75]
CUTS = [T_INTRO, T_S1, T_S2, T_S3, T_CTA]
EXPAND0, EXPAND1 = 12.4, 12.65    # card -> full screen
KICK_T = VO_AT[3] + 1.62          # "Kick"
SLOW = 0.35
IMPACT = KICK_T + (1.2 - 0.62) / SLOW
FLINCH0 = IMPACT + 0.7
CONF_T = VO_AT[3] + 2.64          # "confidence"
LIE_T = VO_AT[4] + 1.38           # "Lie down"
SLAM = VO_AT[4] + 3.55
REG_T = VO_AT[5] + 0.66           # "regret"


def w(k, i):
    return VO_AT[k - 1] + WORDS[k][i][1]


# ---------------- fonts / text ----------------
_F = {}


def F(kind, size, var):
    k = (kind, size, var)
    if k not in _F:
        f = ImageFont.truetype(f"{HERE}/fonts/{kind}.ttf", size); f.set_variation_by_name(var); _F[k] = f
    return _F[k]


def sans(size, var="Black"):
    return F("Inter", size, var)


def serif(size, var="Bold Italic"):
    return F("PlayfairDisplay-Italic", size, var)


_T = {}


def timg(s, f, fill, track=0, shadow=0):
    k = (s, id(f), fill, track, shadow)
    if k in _T:
        return _T[k]
    W = int(sum(f.getlength(c) for c in s) + track * len(s)) + 80
    bb = f.getbbox("Hg"); H = bb[3] + 60
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 40
    for c in s:
        d.text((x, 30), c, font=f, fill=fill + (255,)); x += f.getlength(c) + track
    im = im.crop(im.getbbox())
    if shadow:
        pad = 40; sh = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
        a = im.split()[3].point(lambda v: int(v * shadow))
        sh.paste((0, 0, 0, 255), (pad, pad + 6), a); sh = sh.filter(ImageFilter.GaussianBlur(14))
        sh.alpha_composite(im, (pad, pad)); im = sh
    _T[k] = im
    return im


def put(base, img, cx, cy, s=1.0, a=1.0, anchor="c"):
    if a <= 0.01 or s <= 0.02:
        return
    if abs(s - 1) > 0.01:
        img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BICUBIC)
    if a < 0.99:
        img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v * a)))
    x = cx - img.width / 2 if anchor == "c" else cx if anchor == "l" else cx - img.width
    base.alpha_composite(img, (int(x), int(cy - img.height / 2)))


def pop(t, t0, d=0.32):
    """(scale, alpha) for a pop-in starting at t0"""
    if t < t0:
        return 0, 0
    p = min(1, (t - t0) / d)
    return 0.6 + 0.4 * overshoot(p), min(1, p * 3)


# ---------------- sources ----------------
class Stream:
    """sequential ffmpeg frame reader (low memory); holds the last frame past the end"""

    def __init__(self, path, ss=0.0, vf=None, size=(SW, SH)):
        self.path, self.ss, self.size = path, ss, size
        self.vf = vf or f"fps={FPS},scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH}"
        self.p = None; self.i = -1; self.last = None

    def _open(self):
        if self.p: self.p.kill()
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(self.ss), "-i", self.path, "-vf", self.vf, "-f", "rawvideo",
                                   "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.i = -1

    def get(self, lt):
        n = max(0, int(lt * FPS))
        if self.p is None or n < self.i:
            self._open(); self.last = None
        sz = self.size[0] * self.size[1] * 3
        while self.i < n:
            b = self.p.stdout.read(sz)
            if len(b) < sz:
                break
            self.last = np.frombuffer(b, np.uint8).reshape(self.size[1], self.size[0], 3); self.i += 1
        return self.last


def read_all(path, vf, size):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    n = len(raw) // (size[0] * size[1] * 3)
    return np.frombuffer(raw, np.uint8)[: n * size[0] * size[1] * 3].reshape(n, size[1], size[0], 3)


CL = read_all(CLIP, f"fps={FPS}", (720, 1280))


def clipf(ct):
    f = np.clip(ct * FPS, 0, len(CL) - 1); i = int(f); j = min(i + 1, len(CL) - 1); k = f - i
    if k < 0.05:
        return CL[i]
    return (CL[i].astype(np.float32) * (1 - k) + CL[j].astype(np.float32) * k).astype(np.uint8)


def clip_window(ct, rect, cy=0.56, full=0.0):
    """clip frame cropped to fill rect (w,h); full=1 -> whole 9:16 frame"""
    w_, h_ = rect
    a = clipf(ct); asp = h_ / w_
    ch = 720 * asp; ch = ch + (1280 - ch) * full
    cw = min(720, ch / asp)
    y0 = np.clip(cy * 1280 - ch / 2, 0, 1280 - ch); x0 = (720 - cw) / 2
    im = Image.fromarray(a).crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return im.resize((int(w_), int(h_)), Image.BICUBIC)


REACT = {  # segment -> (file, source start)
    "hook": ("react_01_watch_this.mp4", 0.5, T_HOOK), "intro": ("react_04_slow_clap.mp4", 0.6, T_INTRO),
    "s1": ("react_07_double_take.mp4", 0.6, T_S1), "s2": ("react_02_flinch.mp4", 0.72, FLINCH0),
    "s3": ("react_03_facepalm.mp4", 0.9, T_S3), "cta": ("react_08_shrug_thumbs_down.mp4", 0.5, T_CTA)}
STREAMS = {k: Stream(f"{LIB}/{f}", ss) for k, (f, ss, _) in REACT.items()}


def wall_profile(fr):
    """clean studio-wall colour (below the dark ceiling band), linear across x from the empty side columns"""
    Lc = fr[230:250, :170].reshape(-1, 3).astype(np.float32).mean(0)
    Rc = fr[230:250, -170:].reshape(-1, 3).astype(np.float32).mean(0)
    u = np.linspace(0, 1, SW)[:, None]
    return Lc[None] * (1 - u) + Rc[None] * u          # (SW, 3)


def bag(seg, t, shifted=True):
    fr = STREAMS[seg].get(t - REACT[seg][2])
    if not shifted:
        return Image.fromarray(fr)
    prof = wall_profile(fr)
    out = np.empty((SH, SW, 3), np.float32)
    src = fr[: SH - DY].astype(np.float32)
    # paint out the studio's darker ceiling band, feathering into the real wall; skip anything not wall-coloured (him)
    B0, B1 = 140, 250
    ramp = np.clip((np.arange(SH - DY) - B0) / (B1 - B0), 0, 1)[:, None]
    wallness = np.exp(-np.abs(src - prof[None]).sum(2) / 70)
    k = (1 - ramp) * wallness
    out[DY:] = src * (1 - k[..., None]) + prof[None] * k[..., None]
    g = np.linspace(1.025, 1.0, DY)[:, None, None]
    out[:DY] = prof[None] * g
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# person mask for the hook (fan sits behind him)
_rb = None


def person_mask(im):
    global _rb
    from rembg import new_session, remove
    if _rb is None:
        _rb = new_session("u2net_human_seg")
    small = im.resize((540, 960))
    m = remove(small, session=_rb, only_mask=True).resize((SW, SH), Image.BILINEAR)
    return m.filter(ImageFilter.GaussianBlur(2))


# ---------------- UI pieces ----------------
def rounded_mask(w_, h_, r):
    m = Image.new("L", (w_, h_), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w_ - 1, h_ - 1], r, fill=255); return m


_SHD = {}


def shadow(w_, h_, r, blur=36, alpha=0.38):
    k = (w_, h_, r)
    if k not in _SHD:
        pad = blur * 3; s = Image.new("RGBA", (w_ + pad * 2, h_ + pad * 2), (0, 0, 0, 0))
        ImageDraw.Draw(s).rounded_rectangle([pad, pad, pad + w_, pad + h_], r, fill=(0, 0, 0, int(255 * alpha)))
        _SHD[k] = (s.filter(ImageFilter.GaussianBlur(blur)), pad)
    return _SHD[k]


def card(base, content, x, y, r=40, s=1.0, a=1.0, border=True, shadow_on=True):
    """floating rounded card with soft drop shadow; content is an RGB/RGBA image"""
    if a <= 0.01:
        return
    if abs(s - 1) > 0.005:
        cx, cy = x + content.width / 2, y + content.height / 2
        content = content.resize((max(2, int(content.width * s)), max(2, int(content.height * s))), Image.BICUBIC)
        x, y = cx - content.width / 2, cy - content.height / 2; r = int(r * s)
    w_, h_ = content.size
    c = content.convert("RGBA"); m = rounded_mask(w_, h_, max(1, r))
    if border:
        d = ImageDraw.Draw(c); d.rounded_rectangle([1, 1, w_ - 2, h_ - 2], r, outline=(255, 255, 255, 150), width=3)
    al = np.minimum(np.asarray(c.split()[3]), np.asarray(m)).astype(np.float32) * a
    c.putalpha(Image.fromarray(al.astype(np.uint8)))
    if shadow_on:
        sh, pad = shadow(w_, h_, r)
        if a < 0.99:
            sh = sh.copy(); sh.putalpha(sh.split()[3].point(lambda v: int(v * a)))
        base.alpha_composite(sh, (int(x - pad), int(y - pad + 22)))
    base.alpha_composite(c, (int(x), int(y)))


def cursor(base, x, y, click_dt=None, a=1.0):
    ov = Image.new("RGBA", (120, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    pts = [(20, 10), (20, 98), (42, 78), (58, 112), (72, 106), (57, 72), (86, 72)]
    d.polygon(pts, fill=(255, 255, 255, int(255 * a)), outline=(0, 0, 0, int(255 * a)), width=4)
    if click_dt is not None and 0 <= click_dt < 0.45:
        q = click_dt / 0.45; r = 14 + 46 * ease_out(q)
        g = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([100 - r, 100 - r, 100 + r, 100 + r], outline=(255, 255, 255, int(230 * (1 - q))), width=6)
        base.alpha_composite(g, (int(x - 100), int(y - 100)))
    s = 0.85 if click_dt is not None and 0 <= click_dt < 0.12 else 1.0
    if s != 1: ov = ov.resize((int(120 * s), int(140 * s)))
    base.alpha_composite(ov, (int(x - 20 * s), int(y - 10 * s)))


def toggle(base, label, cx, cy, on, a, s=1.0):
    """iOS-style setting row; on in [0,1] animates the knob"""
    w_, h_ = 560, 132
    c = Image.new("RGBA", (w_, h_), (255, 255, 255, 255)); d = ImageDraw.Draw(c)
    f = sans(50, "SemiBold"); d.text((44, h_ / 2), label, font=f, fill=INK + (255,), anchor="lm")
    tw, th = 150, 84; tx, ty = w_ - 44 - tw, (h_ - th) // 2
    col = tuple(int(200 + (52 - 200) * on) if i == 0 else int(200 + ((199, 89)[i - 1] - 200) * on) for i in range(3))
    d.rounded_rectangle([tx, ty, tx + tw, ty + th], th // 2, fill=col + (255,))
    kx = tx + 6 + (tw - th) * on
    d.ellipse([kx, ty + 6, kx + th - 12, ty + th - 6], fill=(255, 255, 255, 255))
    card(base, c, cx - w_ / 2, cy - h_ / 2, r=40, s=s, a=a, border=False)
    return (tx + tw / 2 + cx - w_ / 2, cy)


def film_flash(im, t):
    """chromatic purple film flash around every cut"""
    for c in CUTS:
        dt = t - c
        if -0.12 <= dt <= 0.2:
            k = 1 - abs(dt) / (0.12 if dt < 0 else 0.2)
            a = np.asarray(im, np.float32)
            yy = np.linspace(0, 1, SH)[:, None, None]
            leak = np.array([200, 70, 255], np.float32) * (0.6 + 0.4 * yy) + np.array([255, 120, 90], np.float32) * (1 - yy) * 0.6
            a = 255 - (255 - a) * (1 - leak / 255 * 0.85 * k)              # screen blend
            im = rgb(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 18 * k)
            im = zoom(im, 1 + 0.06 * k)
    return im


# ---------------- covers for the fan ----------------
FAN_NAMES = ["teeth_4", "atv_4", "knicks_4", "doorbell_4", "dog_4", "piggyback_4", "ladder_4", "prank_4"]
CW, CH = 300, 533
COVERS = [Image.open(f"{COV}/{n}.jpg").convert("RGB").resize((CW, CH), Image.LANCZOS) for n in FAN_NAMES]


def fan(base, t):
    p0 = 0.12
    if t < p0:
        return
    p = min(1, (t - p0) / 0.55); q = overshoot(p)
    drift = 5 * math.sin((t - p0) * 0.9) + 4 * (t - p0)
    piv = (540, 1470); R = 780
    slots = [-64, 64, -48, 48, -32, 32, -16, 16, 0]
    order = [(a, i) for i, a in enumerate(slots)]
    for a0, i in order:
        a = a0 * q + (drift if a0 else 0)
        rad = math.radians(a)
        x = piv[0] + R * math.sin(rad) * q; y = piv[1] - R * math.cos(rad) * q - 0 * (1 - q)
        x = 540 + (x - 540) * q; y = 1150 + (y - 1150) * q
        depth = 1 - 0.18 * abs(a0) / 64
        if a0 == 0:
            ct = 0.35 + ((t - p0) * 0.7) % 1.35
            im = clip_window(ct, (360, 640), full=1.0)
            sc = 1.0
        else:
            im = ImageEnhance.Brightness(COVERS[i % len(COVERS)]).enhance(0.8 + 0.2 * depth); sc = depth
            if abs(a0) >= 32:   # depth of field on the outer cards
                im = im.filter(ImageFilter.GaussianBlur(1.0 + 2.0 * (abs(a0) - 32) / 32))
        layer = Image.new("RGBA", (im.width + 160, im.height + 160), (0, 0, 0, 0))
        card(layer, im, 80, 80, r=30, border=True)
        layer = layer.resize((int(layer.width * sc * (0.3 + 0.7 * q)), int(layer.height * sc * (0.3 + 0.7 * q))), Image.BICUBIC)
        layer = layer.rotate(-a, Image.BICUBIC, expand=True)
        if q < 1:
            layer.putalpha(layer.split()[3].point(lambda v: int(v * min(1, p * 2))))
        base.alpha_composite(layer, (int(x - layer.width / 2), int(y - layer.height / 2)))


# ---------------- frame ----------------
_mask_cache = {}


def frame(t):
    if t < T_INTRO:
        im = hook(t)
    elif t < T_S1:
        im = intro(t)
    elif t < T_S2:
        im = step1(t)
    elif t < T_S3:
        im = step2(t)
    elif t < T_CTA:
        im = step3(t)
    else:
        im = cta(t)
    # gentle drift + word punch-ins
    s = 1.0 + 0.025 * ((t - max(c for c in [0] + CUTS if c <= t)) / 4)
    for pt in [w(1, 1), w(2, 5), KICK_T, w(5, 2), REG_T]:
        if 0 <= t - pt < 0.6:
            s += 0.07 * (1 - ease_out((t - pt) / 0.6))
    im = zoom(im, s)
    im = film_flash(im, t)
    return grain(im, t)


def headline(base, t, parts, y, t0s):
    """parts: [(text, font, color)] laid out on one line, each popping at its own time"""
    imgs = [timg(s, f, c) for s, f, c in parts]
    gap = 26; tot = sum(i.width for i in imgs) + gap * (len(imgs) - 1); x = 540 - tot / 2
    for im, t0 in zip(imgs, t0s):
        sc, a = pop(t, t0)
        put(base, im, x + im.width / 2, y, sc, a); x += im.width + gap


HM = None


def hook_mask(t):
    """cached matte (u2net_human_seg OR u2net, so neither the bag top nor motion-blurred hands drop out),
    3-frame temporal median, hardened and lightly feathered, shifted like the plate"""
    global HM
    if HM is None:
        HM = np.load(f"{SC}/sdraft/hook_masks.npy")
    i = int(np.clip((t - T_HOOK) * FPS, 0, len(HM) - 1))
    m = np.median(HM[max(0, i - 1): i + 2].astype(np.float32), 0) / 255 if 0 < i < len(HM) - 1 else HM[i] / 255.0
    m = np.clip((m - 0.35) / 0.3, 0, 1)
    # nothing of him sits above the bag: find its top edge by colour (kraft brown vs white wall) and clear the matte above it
    fr = STREAMS["hook"].last.astype(np.int16)
    brown = ((fr[..., 0] - fr[..., 2]) > 38) & (fr[..., 0] > 90)
    rows = np.where(brown.sum(1) > 120)[0]
    if len(rows):
        m[: max(0, rows[0] // 2 - 2)] = 0
    full = Image.fromarray((m * 255).astype(np.uint8)).resize((SW, SH), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.6))
    out = Image.new("L", (SW, SH), 0); out.paste(full.crop((0, 0, SW, SH - DY)), (0, DY))
    return out


HBG = None


def hook_bg(fr):
    """seamless studio sweep in the wall's own colour: soft top-light, gentle falloff, lit behind his head"""
    global HBG
    if HBG is None:
        C = wall_profile(fr).mean(0)
        yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
        vert = 1.03 - 0.09 * (yy / SH) ** 1.3
        r = np.sqrt(((xx - 540) / 620) ** 2 + ((yy - 820) / 760) ** 2)
        spot = 10 * np.exp(-r ** 2 * 1.6)
        vig = 1 - 0.07 * np.clip(r - 0.6, 0, None)
        HBG = Image.fromarray(np.clip(C[None, None] * (vert * vig)[..., None] + spot[..., None], 0, 255).astype(np.uint8))
    return HBG


def hook(t):
    b = bag("hook", t)
    m = hook_mask(t)
    base = hook_bg(np.asarray(STREAMS["hook"].last)).convert("RGBA")
    fan(base, t)
    # his shadow falls on the cards behind him
    sh = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    sh.putalpha(ImageChops.offset(m, 18, 26).filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.32)))
    base.alpha_composite(sh)
    fg = b.convert("RGBA"); fg.putalpha(m)
    base.alpha_composite(fg)
    headline(base, t, [("Failing", sans(104), INK), ("this hard?", serif(110), RED)], 215, [w(1, 0), w(1, 1)])
    sc, a = pop(t, w(1, 3), 0.3)
    put(base, timg("IT'S NOT AS EASY AS IT LOOKS", sans(36, "Bold"), INK, track=7), 540, 330, 1, a)
    if t < 0.3:  # snap burst
        q = t / 0.3
        g = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(g); r = 60 + 600 * ease_out(q)
        d.ellipse([540 - r, 1150 - r, 540 + r, 1150 + r], outline=(255, 255, 255, int(255 * (1 - q))), width=10)
        base.alpha_composite(g)
    return bloom(base.convert("RGB"), 0.15)


def intro(t):
    base = bag("intro", t).convert("RGBA")
    sc, a = pop(t, w(2, 0))
    put(base, timg("HERE'S HOW TO", sans(40, "Bold"), INK, track=9), 540, 150, sc, a)
    headline(base, t, [("instantly", serif(120), RED), ("regret", serif(120), RED)], 255, [w(2, 3), w(2, 4)])
    # checklist card
    t0 = w(2, 3) + 0.1
    if t >= t0:
        q = overshoot(min(1, (t - t0) / 0.4)); a = min(1, (t - t0) * 4)
        cw_, ch_ = 820, 420
        c = Image.new("RGBA", (cw_, ch_), (255, 255, 255, 255)); d = ImageDraw.Draw(c)
        for i, s in enumerate(["Find an obstacle", "Kick it", "Reflect"]):
            yy = 70 + i * 128
            ti = t0 + 0.35 + i * 0.22
            on = min(1, max(0, (t - ti) / 0.2))
            d.text((50, yy), f"0{i + 1}", font=serif(64), fill=RED + (int(255 * on),), anchor="lm")
            d.text((150, yy), s, font=sans(52, "SemiBold"), fill=INK + (int(255 * on),), anchor="lm")
            d.rounded_rectangle([cw_ - 110, yy - 30, cw_ - 50, yy + 30], 16, outline=(210, 210, 214, int(255 * on)), width=5)
            if i < 2:
                d.line([(50, yy + 64), (cw_ - 50, yy + 64)], fill=(236, 236, 240, 255), width=2)
        card(base, c, 540 - cw_ / 2, 400 + 80 * (1 - q), r=44, a=a, border=False)
    # STEP BY STEP slam
    ims = [timg(wd, sans(132), INK, track=4) for wd in ["STEP", "BY", "STEP"]]
    x = 540 - (sum(i.width for i in ims) + 2 * 34) / 2
    for i, im in enumerate(ims):
        sc, a = pop(t, w(2, 5 + i), 0.22)
        if a:
            put(base, im, x + im.width / 2, 900, sc * (1 + 0.25 * (1 - a)), a)
        x += im.width + 34
    return base.convert("RGB")


def step_label(base, t, n, chip, t0, chip_t, dark=False):
    col = WHITE if dark else INK; sh = 0.6 if dark else 0
    sc, a = pop(t, t0)
    put(base, timg(f"Step {n}", serif(104), col, shadow=sh), 90 + timg(f"Step {n}", serif(104), col, shadow=sh).width / 2, 140, sc, a)
    sc, a = pop(t, chip_t, 0.28)
    if a:
        c = timg(chip, sans(34, "Bold"), WHITE, track=5)
        pill = Image.new("RGBA", (c.width + 56, c.height + 36), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle([0, 0, pill.width - 1, pill.height - 1], pill.height // 2, fill=RED + (255,))
        pill.alpha_composite(c, (28, 18))
        put(base, pill, 990 - pill.width / 2, 145, sc, a)


def card_in(t, t0):
    if t < t0:
        return 0, 0, 0
    q = min(1, (t - t0) / 0.4)
    return overshoot(q), min(1, q * 3), 80 * (1 - ease_out(q))


def step1(t):
    base = bag("s1", t).convert("RGBA")
    q, a, dy = card_in(t, T_S1 + 0.05)
    lt = t - (T_S1 + 0.25)
    ct = float(np.clip(lt * 0.25, 0, 0.36))
    w_, h_ = CARD[2] - CARD[0], CARD[3] - CARD[1]
    card(base, clip_window(ct, (w_, h_)), CARD[0], CARD[1] + dy, s=0.9 + 0.1 * q, a=a)
    step_label(base, t, 1, "THE OBSTACLE", T_S1 + 0.05, w(3, 5))
    # cursor glides to the sign and clicks on "obstacle"
    sx, sy = 350, 690
    ck = w(3, 5)
    if t > ck - 0.9:
        p = ease_out(min(1, (t - (ck - 0.9)) / 0.8))
        x = 900 + (sx - 900) * p; y = 1150 + (sy - 1150) * p
        if t >= ck:   # highlight ring around the sign
            g = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
            k = min(1, (t - ck) / 0.3)
            d.rounded_rectangle([sx - 100, sy - 245, sx + 100, sy + 235], 30, outline=RED + (int(255 * k),), width=8)
            base.alpha_composite(g)
        cursor(base, x + 30, y + 20, t - ck if t >= ck else None)
    return base.convert("RGB")


def clip_time_s2(t):
    if t < EXPAND0:
        return 0.3 + (t - T_S2) * 0.13
    if t < KICK_T:
        return 0.3 + (EXPAND0 - T_S2) * 0.13 + (t - EXPAND0) * ((0.62 - (0.3 + (EXPAND0 - T_S2) * 0.13)) / (KICK_T - EXPAND0))
    if t < IMPACT:
        return 0.62 + (t - KICK_T) * SLOW
    return 1.2 + (t - IMPACT)


def step2(t):
    if t >= FLINCH0:
        b = bag("s2", t, shifted=False)
        if t - FLINCH0 < 0.12:
            b = radial_blur(b, 0.08 * (1 - (t - FLINCH0) / 0.12))
        return b
    ct = clip_time_s2(t)
    if t < EXPAND0:
        base = bag("s1", t).convert("RGBA")     # double take keeps reacting under the card
        w_, h_ = CARD[2] - CARD[0], CARD[3] - CARD[1]
        card(base, clip_window(ct, (w_, h_)), CARD[0], CARD[1])
        step_label(base, t, 2, "FULL SEND", T_S2 + 0.05, w(4, 1))
        return base.convert("RGB")
    e = ease_in(min(1, (t - EXPAND0) / (EXPAND1 - EXPAND0)))
    x0 = CARD[0] * (1 - e); y0 = CARD[1] * (1 - e); x1 = CARD[2] + (SW - CARD[2]) * e; y1 = CARD[3] + (SH - CARD[3]) * e
    if e < 1:
        base = bag("s1", t).convert("RGBA")
        card(base, clip_window(ct, (int(x1 - x0), int(y1 - y0)), full=e), x0, y0, r=int(40 * (1 - e)))
        im = base.convert("RGB")
    else:
        im = clip_window(ct, (SW, SH), full=1.0)
    if t < IMPACT:
        im = ImageEnhance.Color(im).enhance(1.15)
        base = im.convert("RGBA")
        if t >= CONF_T - 0.35:   # max confidence, mid-air
            on = float(np.clip((t - CONF_T) / 0.18, 0, 1)); sc, a = pop(t, CONF_T - 0.35)
            kx, ky = toggle(base, "Confidence", 540, 330, on, a, sc)
            if t > CONF_T - 0.3:
                p = ease_out(min(1, (t - (CONF_T - 0.3)) / 0.28)); cursor(base, 900 + (kx - 900) * p, 620 + (ky - 620) * p,
                                                                      t - CONF_T if t >= CONF_T else None)
        im = base.convert("RGB")
    else:
        di = t - IMPACT; k = max(0, 1 - di / 0.6)
        cx, cy = 560, 1180
        im = shockwave(im, cx, cy, 120 + 1400 * ease_out(min(1, di / 0.6)))
        im = radial_blur(im, 0.07 * k, cx, cy)
        im = flash(im, 0.55 * max(0, 1 - di / 0.15))
        sh = int(22 * k * math.sin(di * 70)); im = zoom(im, 1.06, dx=sh, dy=-sh)
        im = bloom(im, 0.4 * k)
    return vignette(im, 0.25)


def step3(t):
    base = bag("s3", t).convert("RGBA")
    q, a, dy = card_in(t, T_S3 + 0.05)
    ct = 1.6 + max(0, t - T_S3)
    w_, h_ = CARD[2] - CARD[0], CARD[3] - CARD[1]
    card(base, clip_window(ct, (w_, h_), cy=0.6), CARD[0], CARD[1] + dy, s=0.9 + 0.1 * q, a=a)
    step_label(base, t, 3, "REFLECT", T_S3 + 0.05, w(5, 5))
    if t >= LIE_T - 0.3:
        on = 1 - float(np.clip((t - LIE_T - 0.25) / 0.2, 0, 1)); sc, a2 = pop(t, LIE_T - 0.3)
        kx, ky = toggle(base, "Dignity", 360, 935, on, a2, sc)
        if t > LIE_T - 0.2:
            p = ease_out(min(1, (t - (LIE_T - 0.2)) / 0.4)); cursor(base, 760 + (kx - 760) * p, 1200 + (ky - 1200) * p,
                                                                  t - LIE_T - 0.25 if t >= LIE_T + 0.25 else None,
                                                                  a=max(0, 1 - max(0, t - LIE_T - 0.9) * 3))
    im = base.convert("RGB")
    m0 = LIE_T + 0.6
    if t >= m0:
        fill = min(1, (t - m0) / (SLAM - m0))
        im = regret_meter.draw(im, 8, "SIGN WINS", fill, t, (t - SLAM) if t >= SLAM else None)
    return im


def cta(t):
    base = bag("cta", t).convert("RGBA")
    a = min(1, (t - T_CTA) / 0.25)
    put(base, timg("COMMENT THE WORD", sans(40, "Bold"), INK, track=9), 540, 300, *pop(t, w(6, 0)))
    sc, a2 = pop(t, REG_T - 0.05, 0.4)
    put(base, timg("Regret", serif(230), RED), 540, 455, sc * 1.0, a2)
    # comment field typing the keyword
    t0 = T_CTA + 0.1
    if t >= t0:
        q = overshoot(min(1, (t - t0) / 0.4))
        cw_, ch_ = 860, 140
        c = Image.new("RGBA", (cw_, ch_), (255, 255, 255, 255)); d = ImageDraw.Draw(c)
        d.ellipse([28, 30, 108, 110], fill=(196, 160, 112, 255))
        n = int(np.clip((t - (REG_T - 0.1)) / 0.07, 0, 6)); typed = "regret"[:n]
        f = sans(50, "Medium")
        if n == 0:
            d.text((140, ch_ / 2), "Add a comment...", font=f, fill=(160, 160, 168, 255), anchor="lm")
        else:
            d.text((140, ch_ / 2), typed, font=f, fill=INK + (255,), anchor="lm")
        if int(t * 2.5) % 2 == 0 or 0 < n < 6:
            x = 140 + (f.getlength(typed) if n else 0) + 4; d.line([(x, 45), (x, 95)], fill=INK + (255,), width=4)
        sent = REG_T + 0.75
        col = RED if n == 6 else (210, 210, 214)
        d.ellipse([cw_ - 118, 26, cw_ - 30, 114], fill=col + (255,))
        d.polygon([(cw_ - 92, 50), (cw_ - 52, 70), (cw_ - 92, 90), (cw_ - 84, 70)], fill=(255, 255, 255, 255))
        card(base, c, 540 - cw_ / 2, 610 + 60 * (1 - q), r=70, a=min(1, (t - t0) * 4), border=False)
        if t > sent - 0.5:
            p = ease_out(min(1, (t - (sent - 0.5)) / 0.45))
            cursor(base, 860 + (540 + cw_ / 2 - 74 - 860) * p, 1000 + (680 - 1000) * p, t - sent if t >= sent else None)
    base = base.convert("RGB")
    lw = 430 * (pop(t, T_CTA + 0.05)[0] or 0.01)
    return logo(base, "word", lw, (540, 135), alpha=min(1, max(0, t - T_CTA) * 4), color="black")


# ---------------- audio ----------------
def pcm(path, ss=None, d=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(d)] if d else []) + \
          ["-i", path, "-f", "s16le", "-ac", "2", "-ar", str(sfx.SR), "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.int16)
    return a[: len(a) // 2 * 2].reshape(-1, 2).astype(np.float32) / 32768


def lofi(d, bpm=84):
    SR = sfx.SR; n = int(d * SR); out = np.zeros(n); beat = 60 / bpm; bar = beat * 4
    rng = np.random.default_rng(3)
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
            add(keys(mt(m), bar + 0.4), t + j * 0.018, 0.16)
            add(keys(mt(m), beat * 1.4), t + beat * 2.5 + j * 0.012, 0.07)
        tt = sfx.t(beat * 1.5)
        bs = np.tanh(np.sin(2 * np.pi * mt(root - 12) * tt) * 1.5) * np.exp(-tt * 1.4)
        add(bs, t, 0.32); add(bs, t + beat * 2.5, 0.22)
        for k in (0, 2.5):
            add(sfx.kick(0.35, 110, 45), t + k * beat, 0.42)
        for k in (1, 3):
            add(sfx.lp_fast(sfx.snare(0.25), 3500), t + k * beat + 0.02, 0.2)
        for k in range(8):
            sw = 0.58 if k % 2 else 0
            add(sfx.hat(0.05), t + (k // 2 + sw) * beat if k % 2 else t + k / 2 * beat, 0.09 * rng.uniform(0.6, 1))
        t += bar; b += 1
    crackle = np.zeros(n); idx = rng.integers(0, n, int(d * 25)); crackle[idx] = rng.uniform(-1, 1, len(idx))
    out = sfx.lp_fast(out, 5200) + sfx.hp_fast(crackle, 1500) * 0.25 + sfx.lp_fast(rng.standard_normal(n), 3000) * 0.006
    return out


def snap():
    tt = sfx.t(0.12)
    n = sfx.hp_fast(sfx.rng.standard_normal(len(tt)), 1800) * np.exp(-tt * 90)
    return np.tanh((n * 1.4 + np.sin(2 * np.pi * 1150 * tt) * np.exp(-tt * 120) * 0.5) * 1.6)


def blip(f0=950, f1=620, d=0.08):
    tt = sfx.t(d); f = f0 + (f1 - f0) * tt / d
    return np.sin(2 * np.pi * np.cumsum(f) / sfx.SR) * np.exp(-tt * 45) * 0.6


def tap():
    tt = sfx.t(0.02); return sfx.hp_fast(sfx.rng.standard_normal(len(tt)), 2500) * np.exp(-tt * 260) * 0.5


def tape_stop(x, d=0.35):
    n = int(d * sfx.SR); r = np.linspace(1, 0.05, n); pos = np.cumsum(r)
    pos = np.clip(pos, 0, len(x) - 1).astype(int)
    return x[pos] * np.linspace(1, 0, n) ** 0.5


def build_audio(path):
    SR = sfx.SR; fxb = sfx.Mix(TOTAL); vob = sfx.Mix(TOTAL)
    bed = lofi(TOTAL + 1)
    stop0 = IMPACT - 0.35
    a = bed[: int(stop0 * SR)]
    music = np.zeros(int((TOTAL + 1) * SR))
    music[: len(a)] = a
    ts = tape_stop(bed[int(stop0 * SR):]); music[int(stop0 * SR): int(stop0 * SR) + len(ts)] = ts
    back = FLINCH0 + 0.9
    rest = bed[int(back * SR):]; music[int(back * SR): int(back * SR) + len(rest)] = rest[: len(music) - int(back * SR)]
    music[int(back * SR): int(back * SR) + int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    # sfx
    fxb.add(snap(), 0.1, 0.9); fxb.add(sfx.whoosh(0.45), 0.08, 0.5); fxb.add(sfx.kick(0.4, 120, 40), 0.12, 0.5)
    for k in range(8):
        fxb.add(blip(1200 - k * 60, 800), 0.16 + k * 0.045, 0.12, pan=(k % 2 * 2 - 1) * 0.5)
    for c in CUTS:
        fxb.add(sfx.whoosh(0.3), c - 0.18, 0.45); fxb.add(sfx.glitch(0.12), c - 0.02, 0.12)
    pops = [w(1, 0), w(1, 1), w(2, 3), w(2, 4), T_S1 + 0.05, w(3, 5), T_S2 + 0.05, w(4, 1), T_S3 + 0.05, w(5, 5), T_CTA + 0.1, REG_T]
    pops += [w(2, 3) + 0.45 + i * 0.22 for i in range(3)]
    for p in pops:
        fxb.add(blip(), p, 0.3)
    for i in range(3):
        fxb.add(sfx.kick(0.3, 140, 50), w(2, 5 + i), 0.55); fxb.add(sfx.tick(), w(2, 5 + i), 0.4)
    for c in [w(3, 5), CONF_T, LIE_T + 0.25, REG_T + 0.75]:
        fxb.add(sfx.tick(), c, 0.5); fxb.add(tap(), c, 0.6)
    for i in range(6):
        fxb.add(tap(), REG_T - 0.1 + i * 0.07, 0.45)
    # the fail: clip audio realtime -> slowed -> impact
    ca = pcm(CLIP)
    seg = lambda a_, b_: ca[int(a_ * SR): int(b_ * SR)]
    fxb.add(sfx.riser(KICK_T - EXPAND0), EXPAND0, 0.35)
    fxb.add(seg(0.5, 0.62), KICK_T - 0.12, 0.8)
    s = seg(0.62, 1.2); nn = int((IMPACT - KICK_T) * SR)
    fxb.add(s[np.minimum((np.arange(nn) * SLOW).astype(int), len(s) - 1)], KICK_T, 0.6)
    fxb.add(slide_whistle(IMPACT - KICK_T - 0.05), KICK_T, 0.12)
    fxb.add(seg(1.2, 1.9), IMPACT, 1.0); fxb.add(sfx.boom(1.8), IMPACT, 1.0); fxb.add(sfx.kick(0.5, 120, 38), IMPACT, 0.9)
    fxb.add(seg(1.6, 1.6 + (T_CTA - T_S3)), T_S3, 0.35)
    # reactions (quiet, under the bed)
    for k, (f, ss, t0) in REACT.items():
        end = {"hook": T_INTRO, "intro": T_S1, "s1": EXPAND1, "s2": T_S3, "s3": T_CTA, "cta": TOTAL}[k]
        fxb.add(pcm(f"{LIB}/{f}", ss, end - t0), t0, 0.5 if k != "s2" else 0.9)
    # meter
    m0 = LIE_T + 0.6
    for k in range(1, 9):
        fxb.add(sfx.tick(), m0 + (SLAM - m0) * k / 8, 0.3)
    fxb.add(sfx.braam(1.4, 49), SLAM, 0.45); fxb.add(sfx.kick(), SLAM, 0.6)
    for v, at in zip(VO, VO_AT):
        vob.add(pcm(v), at, 1.0)
    N = int(TOTAL * SR); fx_ = fxb.buf[:N]; vo = vob.buf[:N]
    mus = np.stack([music[:N], music[:N]], 1)
    env = np.convolve(np.abs(vo).max(1), np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
    duck = 1 - 0.5 * np.clip(env / (env.max() + 1e-9) * 4, 0, 1)
    fx_ = fx_ / (np.abs(fx_).max() + 1e-9); mus = mus / (np.abs(mus).max() + 1e-9)
    mix = (fx_ * 0.62 + mus * 0.32) * duck[:, None] + vo / (np.abs(vo).max() + 1e-9) * 0.95
    mix = np.tanh(mix * 1.2) / np.tanh(1.2)
    fade = np.ones(N); fade[-int(0.4 * SR):] = np.linspace(1, 0, int(0.4 * SR))
    open(path, "wb").write((mix * fade[:, None] * 32767 * 0.92).astype(np.int16).tobytes())


def render(out):
    raw = out + ".raw"; build_audio(raw)
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}", "-r", str(FPS),
                          "-i", "-", "-f", "s16le", "-ar", str(sfx.SR), "-ac", "2", "-i", raw,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "12M", "-bufsize", "24M",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out],
                         stdin=subprocess.PIPE)
    for fi in range(n):
        p.stdin.write(frame(fi / FPS).tobytes())
        if fi % 60 == 0: print(f"{fi}/{n}", flush=True)
    p.stdin.close(); p.wait(); os.remove(raw)


if __name__ == "__main__":
    print(f"impact {IMPACT:.2f} kick {KICK_T:.2f} slam {SLAM:.2f} total {TOTAL}")
    if sys.argv[1] == "--preview":
        ts = [float(x) for x in sys.argv[3:]]
        ims = [frame(x).resize((270, 480)) for x in ts]
        s = Image.new("RGB", (280 * len(ims), 480), "gray")
        for i, x in enumerate(ims): s.paste(x, (i * 280, 0))
        s.save(sys.argv[2])
    else:
        render(sys.argv[1]); print("done", sys.argv[1])

"""Instant Regrets x kinetic editorial reel style (rough draft).
Huge condensed cream type rotoscoped BEHIND the subject, tilted floating video cards (Paper Bag reactions) with thin
black outlines, camera rolls / whip pans, speed ramps, snap zooms, desaturated film grade, trap beat with cuts on
the beat, seamless loop back to frame 1. Jokes aimed at the furniture."""
import math, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import sfx
from fx import ease_out, ease_in, overshoot, logo
from short_v4 import radial_blur, whip, bloom, grain, vignette
from short_v3 import zoom, rgb, flash, slide_whistle, bonk
import regret_meter

HERE = os.path.dirname(os.path.abspath(__file__)); SC = os.path.dirname(HERE)
SW, SH, FPS = 1080, 1920, 30
LIB = "/home/user/agents-in-sdlc/deliverables/reaction_library"
CLIP = f"{SC}/uploads/clipR3.mp4"
CREAM = (242, 236, 222); INK = (14, 14, 16)
ANTON = f"{HERE}/fonts/Anton-Regular.ttf"

BPM = 140; BEAT = 60 / BPM; BAR = 4 * BEAT
S1, S1B, S2, S3, IMP, S4, LOOP, TOTAL = 0, BAR, 2 * BAR, 3 * BAR, 4 * BAR, 5 * BAR, 7 * BAR - 0.1, 7 * BAR + 0.15
CUTS = [S2, S3, S4]
CLAP_SS = 1.0; CLAPS = [S4 + x - CLAP_SS for x in (1.32, 2.10, 2.84, 3.58)]
SLAM = CLAPS[3]

# speed ramps: (timeline t0, t1, clip c0, c1)
RAMP = [(S1, S1B, 0.0, 1.2), (S1B, S2, 1.2, 1.9),
        (S2, S3, 1.9, 3.6),
        (S3, IMP - 0.45, 2.2, 2.95), (IMP - 0.45, IMP + 0.45, 2.95, 3.25), (IMP + 0.45, S4, 3.25, 5.0)]


def clip_t(t):
    for a, b, c0, c1 in RAMP:
        if a <= t < b:
            return c0 + (c1 - c0) * (t - a) / (b - a)
    return 0.0


# ---------------- sources ----------------
def read_all(path, vf, w, h):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw, np.uint8)[: n * w * h * 3].reshape(n, h, w, 3)


CL = read_all(CLIP, "fps=25,scale=720:720", 720, 720)   # square source: shown whole on a blurred backdrop
CM = np.zeros((0, 1270, 720), np.uint8)   # no clean matte on this clip (motion blur), so no behind-type section


def grade(a):
    """desaturated urban film: muted colour, lifted blacks, cool shadows / warm highlights"""
    a = a.astype(np.float32) / 255
    l = a.mean(2, keepdims=True)
    a = l + (a - l) * 0.72
    a = (a - 0.5) * 1.1 + 0.5
    a = 0.045 + a * 0.93
    sh = np.clip(1 - l * 1.8, 0, 1); hi = np.clip(l * 1.6 - 0.6, 0, 1)
    a += sh * np.array([-0.012, 0.0, 0.028]) + hi * np.array([0.03, 0.012, -0.02])
    return np.clip(a * 255, 0, 255).astype(np.uint8)


def clip_frame(ct):
    """graded clip frame + kid matte at 1080x1920 (cover)"""
    i = int(np.clip(round(ct * 25), 0, len(CL) - 1))
    sq = Image.fromarray(grade(CL[i]))
    bg = sq.resize((1920, 1920), Image.BILINEAR).crop((420, 0, 1500, 1920)).filter(ImageFilter.GaussianBlur(40))
    f = Image.eval(bg, lambda v: int(v * 0.55))
    f.paste(sq.resize((1080, 1080), Image.BICUBIC), (0, 660))
    if i >= len(CM):
        return f, Image.new("L", (SW, SH), 0)
    lo, hi = max(0, i - 1), min(len(CM), i + 2)
    m = np.median(CM[lo:hi].astype(np.float32), 0)
    m = np.clip((m - 110) / 60, 0, 1) * 255
    m = Image.fromarray(m.astype(np.uint8)).resize((1088, 1920), Image.BICUBIC).crop((4, 0, 1084, 1920))
    m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(2.2))
    return f, m


class Stream:
    def __init__(self, path, ss=0.0, vf=None):
        self.path, self.ss = path, ss
        self.vf = vf or f"fps={FPS},scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH}"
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


# floating cards: (reaction, src start, on-screen start, end, centre, tilt)
CARDS = []   # no floating Paper Bag cards: he appears only in the closing reaction
CSTREAM = [Stream(f"{LIB}/{c[0]}", c[1]) for c in CARDS]
CLAP = Stream(f"{LIB}/react_04_slow_clap.mp4", CLAP_SS)
PM = np.load(f"{SC}/sdraft/clap_masks.npy")

# ---------------- type ----------------
_T = {}


def word_img(s, width):
    k = (s, width)
    if k not in _T:
        f = ImageFont.truetype(ANTON, 400)
        im = Image.new("RGBA", (int(f.getlength(s)) + 200, 620), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((100, 60), s, font=f, fill=CREAM + (255,))
        im = im.crop(im.getbbox())
        _T[k] = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    return _T[k]


# (start, end, line1, line2, centre y)
TYPE = [(S1, S1B, "INSTANT", "REGRETS", 380), (S1B, S2, "ONE MORE", "SPIN", 380),
        (S2, S3, "WRONG", "WAY", 380), (S3, IMP, "INSTANT", "REPLAY", 380), (IMP, S4, "MIRROR", "UNDEFEATED", 380),
        (S4, TOTAL, "MIRROR", "1 — 0", 290)]


def type_layer(t):
    lay = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    for a, b, l1, l2, cy in TYPE:
        if not (a <= t < b):
            continue
        lt = t - a; q = ease_out(min(1, lt / 0.22))
        s = 1.28 - 0.28 * q + 0.025 * lt                       # slam in, then slow camera-push drift
        rot = -2.2 + 1.6 * lt                                     # tracked roll
        W_ = 760 if a < S4 else 940
        im1 = word_img(l1, W_); im2 = word_img(l2, W_ if len(l2) > 5 else int(W_ * 0.6)) if a < S4 else word_img(l2, 400)
        gap = 18
        blk = Image.new("RGBA", (W_, im1.height + gap + im2.height), (0, 0, 0, 0))
        blk.alpha_composite(im1, (0, 0)); blk.alpha_composite(im2, ((W_ - im2.width) // 2, im1.height + gap))
        lim = 760 if a < S4 else 400      # outro score stays above his head
        if blk.height > lim:
            blk = blk.resize((int(blk.width * lim / blk.height), lim), Image.LANCZOS)
        blk = blk.resize((int(blk.width * s), int(blk.height * s)), Image.BICUBIC).rotate(rot, Image.BICUBIC, expand=True)
        if lt < 0.08:
            blk.putalpha(blk.split()[3].point(lambda v: int(v * lt / 0.08)))
        x, y = int(540 - blk.width / 2), int(cy - blk.height / 2)
        sh = Image.new("RGBA", blk.size, (0, 0, 0, 0)); sh.putalpha(blk.split()[3].point(lambda v: int(v * 0.5)))
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (x + 6, y + 14))
        lay.alpha_composite(blk, (x, y))
    return lay


def card_layer(t, lay):
    for k, (f, ss, a, b, (cx, cy), tilt) in enumerate(CARDS):
        if not (a <= t < b):
            continue
        fr = CSTREAM[k].get(t - a)
        if fr is None:
            continue
        im = Image.fromarray(fr).crop((190, 140, 890, 1073)).resize((300, 400), Image.BICUBIC)
        lt = t - a; q = overshoot(min(1, lt / 0.3)); out_k = ease_in(min(1, max(0, (t - (b - 0.12)) / 0.12)))
        c = Image.new("RGBA", (300 + 120, 400 + 120), (0, 0, 0, 0))
        sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([60, 74, 360, 474], fill=(0, 0, 0, 150))
        c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
        c.paste(im, (60, 60)); ImageDraw.Draw(c).rectangle([60, 60, 359, 459], outline=INK + (255,), width=6)
        sc = (0.55 + 0.45 * q) * (1 - 0.3 * out_k)
        c = c.resize((int(c.width * sc), int(c.height * sc)), Image.BICUBIC).rotate(tilt + 22 * (1 - q) * np.sign(tilt), Image.BICUBIC, expand=True)
        if out_k > 0:
            c.putalpha(c.split()[3].point(lambda v: int(v * (1 - out_k))))
        lay.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))


# ---------------- outro backdrop ----------------
_BG = None


def dark_bg():
    global _BG
    if _BG is None:
        yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
        r = np.sqrt(((xx - 540) / 700) ** 2 + ((yy - 760) / 900) ** 2)
        base = 34 - 22 * np.clip(r, 0, 1.4) / 1.4
        a = np.stack([base * 1.02, base * 1.0, base * 1.05], 2) + 26 * np.exp(-r ** 2 * 3)[..., None] * np.array([1.0, 0.86, 0.72])
        _BG = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return _BG


def bag_matte(lt, fr):
    i = int(np.clip(lt * FPS, 0, len(PM) - 1))
    m = np.median(PM[max(0, i - 1): i + 2].astype(np.float32), 0) / 255
    m = np.clip((m - 0.35) / 0.3, 0, 1)
    f16 = fr.astype(np.int16); brown = ((f16[..., 0] - f16[..., 2]) > 38) & (f16[..., 0] > 90)
    rows = np.where(brown.sum(1) > 120)[0]
    if len(rows):
        m[: max(0, rows[0] // 2 - 2)] = 0
    im = Image.fromarray((m * 255).astype(np.uint8)).resize((SW, SH), Image.BILINEAR)
    return im.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.6))


# ---------------- frame ----------------
def scene(t):
    if t < S4:
        f, m = clip_frame(clip_t(t))
        base = Image.eval(f, lambda v: int(v * 0.8)).convert("RGBA")
        lay = type_layer(t)
        if False:       # behind-type only with a clean matte (none on this clip): the big kid tucks in front of the type
            base.alpha_composite(lay)
            fg = f.convert("RGBA"); fg.putalpha(m); base.alpha_composite(fg)
        else:           # fast shots: type sits in clean space above the toddler, nothing cut through it
            base.alpha_composite(lay)
        return base.convert("RGB")
    if t >= LOOP:   # seamless loop: roll back into frame 1
        f, m = clip_frame(0.0)
        base = Image.eval(f, lambda v: int(v * 0.8)).convert("RGBA"); base.alpha_composite(type_layer(S1 + 0.3)); fg = f.convert("RGBA"); fg.putalpha(m)
        base.alpha_composite(fg); return base.convert("RGB")
    lt = t - S4
    fr = CLAP.get(lt)
    graded = Image.fromarray(grade(fr))
    base = dark_bg().convert("RGBA")
    base.alpha_composite(type_layer(t))
    fg = graded.convert("RGBA"); fg.putalpha(bag_matte(lt, fr))
    fg = fg.resize((int(SW * 0.85), int(SH * 0.85)), Image.BICUBIC)
    base.alpha_composite(fg, (int(SW * 0.075), 379))
    im = base.convert("RGB")
    m0 = S4 + 0.5
    fill = min(1, max(0, (t - m0) / (SLAM - m0)))
    im = regret_meter.draw(im, 7, "MIRROR WINS", fill, t, (t - SLAM) if t >= SLAM else None)
    return logo(im, "word", 300, (540, 1800), alpha=min(1, lt * 3), color="white")


def roll(im, dt, sign):
    """camera roll transition: rotate + radial blur, overscanned"""
    k = max(0.0, 1 - abs(dt) / 0.16)
    if k <= 0:
        return im
    ang = sign * 32 * k * (1 if dt < 0 else -1)
    acc = np.zeros((SH, SW, 3), np.float32)
    for j in range(4):
        r = zoom(im, 1.45).rotate(ang * (0.7 + 0.1 * j), Image.BICUBIC)
        acc += np.asarray(r, np.float32)
    return Image.fromarray((acc / 4).astype(np.uint8))


def frame(t):
    im = scene(t)
    # snap zooms on each cut + impact punch
    s = 1.0
    for c in [S1B, S2, S3, S4]:
        if 0 <= t - c < 0.28:
            s += 0.12 * (1 - ease_out((t - c) / 0.28))
    if 0 <= t - IMP < 0.5:
        d = t - IMP; s += 0.2 * (1 - ease_out(d / 0.5))
        sh = int(16 * (1 - d / 0.5) * math.sin(d * 75)); im = zoom(im, s, dx=sh, dy=-sh); s = 1.0
        im = flash(im, 0.35 * max(0, 1 - d / 0.1))
    if s != 1.0:
        im = zoom(im, s)
    # transitions on the beat
    for c, kind in [(S2, "roll"), (S3, "whip"), (S4, "roll"), (LOOP, "roll")]:
        dt = t - c
        if -0.16 <= dt <= 0.16:
            if kind == "roll":
                im = roll(im, dt, 1 if c != S4 else -1)
            else:
                im = whip(im, 520 * (1 - abs(dt) / 0.16))
    if t >= S4 and t < LOOP:
        im = vignette(im, 0.25)
    return grain(im, t)


# ---------------- audio ----------------
def pcm(path, ss=None, d=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(d)] if d else []) + \
          ["-i", path, "-f", "s16le", "-ac", "2", "-ar", str(sfx.SR), "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.int16)
    return a[: len(a) // 2 * 2].reshape(-1, 2).astype(np.float32) / 32768


def b808(d, f0=55, glide=None):
    tt = sfx.t(d); f = np.full_like(tt, f0)
    if glide: f = f0 * (glide / f0) ** np.clip(tt / d, 0, 1)
    f = f * (1 + 1.5 * np.exp(-tt * 40))
    x = np.sin(2 * np.pi * np.cumsum(f) / sfx.SR)
    return np.tanh(x * 2.2) * np.minimum(tt / 0.004, 1) * np.exp(-tt * 1.6)


def clap_sfx():
    tt = sfx.t(0.25); n = sfx.hp_fast(sfx.rng.standard_normal(len(tt)), 900)
    env = sum(np.exp(-np.clip(tt - o, 0, None) * 60) * (tt >= o) for o in (0, 0.011, 0.022)) * 0.5 + np.exp(-tt * 14) * (tt > 0.022)
    return np.tanh(n * env * 1.2)


def bell(f, d=0.8):
    tt = sfx.t(d)
    return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 6)) * np.exp(-tt * 3.5) * np.minimum(tt / 0.003, 1)


def beat(d):
    SR = sfx.SR; n = int(d * SR); out = np.zeros(n); rng = np.random.default_rng(5)

    def add(x, at, g):
        i = int(at * SR)
        if 0 <= i < n:
            m = min(len(x), n - i); out[i:i + m] += x[:m] * g
    mt = lambda m: 440 * 2 ** ((m - 69) / 12)
    roots = [45, 45, 41, 43, 45, 45, 41, 40]          # A A F G | A A F E  (808 roots)
    mel = [69, 72, 76, 72, 69, 72, 74, 71]
    nb = int(d / BAR) + 1
    for b in range(nb):
        t0 = b * BAR; r = roots[b % len(roots)]
        drop = not (S3 + 3 * BEAT <= t0 + 3 * BEAT < IMP)    # one-beat stop before the impact
        add(b808(BAR * 0.9, mt(r - 12)), t0, 0.9)
        add(sfx.kick(0.3, 130, 50), t0, 0.7)
        add(sfx.kick(0.3, 130, 50), t0 + 2.5 * BEAT, 0.55); add(b808(BEAT * 1.2, mt(r - 12)), t0 + 2.5 * BEAT, 0.6)
        add(clap_sfx(), t0 + 2 * BEAT, 0.55)
        for k in range(8):
            add(sfx.hat(0.04), t0 + k * BEAT / 2, 0.16 * rng.uniform(0.7, 1))
        if b % 2 == 1:   # 1/32 hat roll into the next bar
            for k in range(8):
                add(sfx.hat(0.025), t0 + 3 * BEAT + k * BEAT / 8, 0.1 + 0.01 * k)
        for k, m in enumerate(mel[(b * 2) % 8:(b * 2) % 8 + 2]):
            add(bell(mt(m + 12)), t0 + k * 2 * BEAT + BEAT * 0.5, 0.09)
    # stop one beat before impact
    i0, i1 = int((IMP - BEAT) * SR), int(IMP * SR)
    out[i0:i1] *= np.linspace(1, 0, i1 - i0) ** 3
    # intro bar is filtered (muffled) -> full beat on bar 2
    i = int(S1B * SR); out[:i] = sfx.lp_fast(out[:i], 700)
    crackle = np.zeros(n); idx = rng.integers(0, n, int(d * 20)); crackle[idx] = rng.uniform(-1, 1, len(idx))
    return out + sfx.hp_fast(crackle, 1500) * 0.18


def build_audio(path):
    SR = sfx.SR; N = int(TOTAL * SR); fxb = sfx.Mix(TOTAL)
    mus = beat(TOTAL + 0.5)[:N]
    # clip audio through the speed ramps
    ca = pcm(CLIP); clipbuf = np.zeros((N, 2))
    for a, b, c0, c1 in RAMP:
        i0, i1 = int(a * SR), int(b * SR)
        src = (c0 + (c1 - c0) * (np.arange(i1 - i0) / (i1 - i0))) * SR
        clipbuf[i0:i1] = ca[np.clip(src.astype(int), 0, len(ca) - 1)]
    fxb.add(clipbuf, 0, 0.55)
    for c in [S2, S4, LOOP]:
        fxb.add(sfx.whoosh(0.4), c - 0.25, 0.6)
    fxb.add(sfx.whoosh(0.3), S3 - 0.18, 0.6)
    fxb.add(slide_whistle(0.7), S1B + 0.15, 0.22)
    fxb.add(sfx.riser(BEAT), IMP - BEAT, 0.35)
    fxb.add(bonk(), IMP, 0.8); fxb.add(sfx.boom(1.2), IMP, 0.55); fxb.add(sfx.kick(0.45, 120, 40), IMP, 0.8)
    for a, *_ in TYPE[1:]:
        fxb.add(sfx.kick(0.2, 160, 60), a, 0.25)
    for _, _, a, *_ in CARDS:
        fxb.add(sfx.tick(), a, 0.35)
    fxb.add(pcm(f"{LIB}/react_04_slow_clap.mp4", CLAP_SS, LOOP - S4), S4, 1.3)
    m0 = S4 + 0.5
    for k in range(1, 7):
        fxb.add(sfx.tick(), m0 + (SLAM - m0) * k / 6, 0.3)
    fxb.add(sfx.braam(1.0, 49), SLAM, 0.3)
    fx_ = fxb.buf[:N]; fx_ = fx_ / (np.abs(fx_).max() + 1e-9)
    mus = mus / (np.abs(mus).max() + 1e-9)
    mix = fx_ * 0.7 + np.stack([mus, mus], 1) * 0.55
    mix = np.tanh(mix * 1.3) / np.tanh(1.3)
    open(path, "wb").write((mix * 32767 * 0.9).astype(np.int16).tobytes())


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
    print(f"bar {BAR:.3f} impact {IMP:.2f} outro {S4:.2f} slam {SLAM:.2f} total {TOTAL:.2f}")
    if sys.argv[1] == "--preview":
        ts = [float(x) for x in sys.argv[3:]]
        ims = [frame(x).resize((270, 480)) for x in ts]
        s = Image.new("RGB", (280 * len(ims), 480), "gray")
        for i, x in enumerate(ims): s.paste(x, (i * 280, 0))
        s.save(sys.argv[2])
    else:
        render(sys.argv[1]); print("done", sys.argv[1])

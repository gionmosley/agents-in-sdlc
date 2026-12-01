"""Instant Regrets Short v3 — full-bleed 9:16, reference style (raw fail, match cuts, FAIL! sticker,
yellow pop captions, cartoon SFX) + Paper Bag guy BEFORE and AFTER the fail, loopable."""
import math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
from fx import load_frames, font, ease_out, ease_in, overshoot, ANTON, POPX, RED, FPS
import sfx

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
SW, SH = 1080, 1920
OUT = "/home/user/agents-in-sdlc/deliverables/shorts_v3"
os.makedirs(OUT, exist_ok=True)
EMOJI = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
YELLOW = (255, 228, 0)

M = load_frames("montage.mp4", 1280, 720)
F = load_frames("finale.mp4", 1280, 720)


def vcrop_arr(a, cx):
    h, w = a.shape[:2]; cw = int(h * 9 / 16)
    x0 = int(np.clip(cx * w - cw / 2, 0, w - cw))
    im = Image.fromarray(a[:, x0:x0 + cw]).resize((SW, SH), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(2.0, 70, 2))


def still(path, cx_px):
    im = Image.open(path).convert("RGB"); h = im.height; cw = int(h * 9 / 16)
    x0 = int(np.clip(cx_px - cw / 2, 0, im.width - cw))
    return im.crop((x0, 0, x0 + cw, h)).resize((SW, SH), Image.LANCZOS)


BEFORE_SRC = 4.9                       # finale: standing, facing camera (video)
AFTER_SRC = 6.8                        # finale: close-up head shake (video)
EYE = (380, 421)                       # left eye hole at the end of the BEFORE shot


def bag_video(src):
    return ImageEnhance.Contrast(vcrop_arr(F[min(int(src * FPS), len(F) - 1)], 0.5)).enhance(1.06)
CREEK_CX = 0.47


def creek(src):
    return ImageEnhance.Color(ImageEnhance.Contrast(vcrop_arr(M[min(int(src * FPS), len(M) - 1)], CREEK_CX)).enhance(1.12)).enhance(1.2)


def zoom(im, s, cx=SW / 2, cy=SH / 2, dx=0, dy=0):
    if s == 1 and not dx and not dy:
        return im
    cw, ch = SW / s, SH / s
    x0 = min(max(cx - cw / 2 + dx, 0), SW - cw); y0 = min(max(cy - ch / 2 + dy, 0), SH - ch)
    return im.transform((SW, SH), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)


def rgb(im, px):
    px = int(px)
    if px <= 0:
        return im
    a = np.asarray(im); o = a.copy(); o[:, px:, 0] = a[:, :-px, 0]; o[:, :-px, 2] = a[:, px:, 2]
    return Image.fromarray(o)


def flash(im, a, col=(255, 255, 255)):
    return Image.blend(im, Image.new("RGB", (SW, SH), col), min(1, a)) if a > 0 else im


def vhs(im, t):
    a = np.asarray(ImageEnhance.Color(im).enhance(0.4)).astype(np.int16)
    a[::4] = a[::4] * 0.7
    r = np.random.default_rng(int(t * 1000))
    for _ in range(3):
        y = r.integers(0, SH - 40); a[y:y + 30] = np.roll(a[y:y + 30], r.integers(-60, 60), axis=1)
    return rgb(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 12)


def cap(im, s, cy, p, size=150, fill=YELLOW):
    """yellow all-caps pop caption (reference style)"""
    if p <= 0:
        return im
    sc = 1.45 - 0.45 * overshoot(min(1, p / 0.12 if p < 1 else 1))
    f = font(ANTON, int(size * sc))
    bb = f.getbbox(s, stroke_width=12)
    L = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text((20 - bb[0] + 6, 20 - bb[1] + 9), s, font=f, fill=(0, 0, 0, 160), stroke_width=12, stroke_fill=(0, 0, 0, 160))
    d.text((20 - bb[0], 20 - bb[1]), s, font=f, fill=fill + (255,), stroke_width=12, stroke_fill=(0, 0, 0))
    im = im.convert("RGBA"); im.alpha_composite(L, (int(SW / 2 - L.width / 2), int(cy - L.height / 2))); return im.convert("RGB")


def sticker(im, p, cy=330, word="FAIL!"):
    """white word on black box, slight tilt (reference style, no emoji)"""
    if p <= 0:
        return im
    sc = max(0.05, 1.6 - 0.6 * overshoot(min(1, p / 0.15)))
    f = font(ANTON, 190); tw = int(f.getlength(word))
    L = Image.new("RGBA", (tw + 70, 250), (10, 10, 10, 255)); ImageDraw.Draw(L).text((35, 0), word, font=f, fill=(255, 255, 255))
    L = L.rotate(-4, Image.BICUBIC, expand=True)
    L = L.resize((int(L.width * sc), int(L.height * sc)), Image.BICUBIC)
    im = im.convert("RGBA"); im.alpha_composite(L, (int(SW / 2 - L.width / 2), int(cy - L.height / 2))); return im.convert("RGB")


def words(im, seq, lt, cy):
    """seq: [(start, text)] — show latest word-group with pop"""
    cur = [(s, w) for s, w in seq if lt >= s]
    if cur:
        s, w = cur[-1]; im = cap(im, w, cy, lt - s + 1e-3)
    return im


def meter(im, p, t):
    x0, y0, w, h = 140, 1380, 800, 70
    im = cap(im, "REGRET LEVEL", y0 - 80, 1, size=96, fill=(255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 35, fill=(15, 15, 15), outline=(255, 255, 255), width=6)
    fw = int((w - 20) * ease_out(min(1, p)))
    if fw > 20:
        col = YELLOW if p < 0.55 else RED
        d.rounded_rectangle([x0 + 10, y0 + 10, x0 + 10 + fw, y0 + h - 10], 25, fill=col)
    if p >= 1:
        im = cap(im, "MAX", y0 + 190, 1, size=170 + 10 * math.sin(t * 20), fill=RED)
    return im


# ---------------- timeline ----------------
PEAK = 13.15                      # splash peak (flash-forward + loop frame)
A0, A1 = 0.0, 0.45                # flash-forward
B1 = 0.85                         # rewind
C1 = 2.35                         # BEFORE: bag guy
RUN0, SLOW0, SLOW1, END_SRC = 11.95, 12.55, 13.25, 13.75
SLOW = 0.33
D_RT1 = SLOW0 - RUN0; D_SL = (SLOW1 - SLOW0) / SLOW; D_RT2 = END_SRC - SLOW1
D1 = C1 + D_RT1 + D_SL + D_RT2    # FAIL end
IMPACT_SRC = 12.85
IMPACT_T = C1 + D_RT1 + (IMPACT_SRC - SLOW0) / SLOW
E1 = D1 + 1.4                     # AFTER 1: facepalm
F1 = E1 + 1.8                     # AFTER 2: head shake + meter
TOTAL = F1 + 0.33                 # loop tail
print(f"total {TOTAL:.2f}s impact at {IMPACT_T:.2f}s")


def fail_src(t):
    lt = t - C1
    if lt < D_RT1:
        return RUN0 + lt
    if lt < D_RT1 + D_SL:
        return SLOW0 + (lt - D_RT1) * SLOW
    return SLOW1 + (lt - D_RT1 - D_SL)


def frame(t):
    if t < A1:  # FLASH-FORWARD: start on the peak of the fail
        p = t / A1
        im = zoom(creek(PEAK), 1.18 - 0.12 * ease_out(p), dx=18 * (1 - p) * math.sin(t * 90))
        im = flash(im, 0.9 - p * 6)
        im = rgb(im, 14 * (1 - p))
        return sticker(im, t + 0.001)
    if t < B1:  # REWIND scrub
        p = (t - A1) / (B1 - A1)
        im = vhs(creek(PEAK - (PEAK - RUN0) * ease_in(p)), t)
        d = ImageDraw.Draw(im)
        for k in range(2):  # drawn rewind arrows
            x = 230 - k * 70
            d.polygon([(x, 270), (x, 350), (x - 70, 310)], fill=(255, 255, 255), outline=(0, 0, 0))
        return cap(im, "REWIND", 310, 1, size=110, fill=(255, 255, 255))
    if t < C1:  # BEFORE: paper bag guy
        lt = t - B1
        im = bag_video(BEFORE_SRC + lt)
        if lt < 0.1:
            im = rgb(flash(im, 0.6 * (1 - lt / 0.1)), 18 * (1 - lt / 0.1))
        im = words(im, [(0.05, "HE SAID"), (0.4, "HE COULD"), (0.75, "JUMP IT")], lt, 1300)
        # zoom-through the eye hole into the fail
        zt = t - (C1 - 0.28)
        if zt > 0:
            q = ease_in(zt / 0.28)
            im = zoom(im, 1 + 14 * q, cx=EYE[0], cy=EYE[1])
            im = flash(im, max(0, (q - 0.6) / 0.4), (0, 0, 0))
        return im
    if t < D1:  # THE FAIL: realtime -> speed ramp slow-mo -> impact -> realtime
        src = fail_src(t)
        lt = t - C1
        im = creek(src)
        if lt < 0.18:  # emerge from the eye-hole black
            im = flash(zoom(im, 1.25 - 0.25 * ease_out(lt / 0.18)), 1 - lt / 0.18, (0, 0, 0))
        di = t - IMPACT_T
        if 0 <= di < 0.5:
            k = 1 - di / 0.5
            im = zoom(im, 1 + 0.14 * k, dx=26 * k * math.sin(di * 95), dy=20 * k * math.cos(di * 80))
            im = rgb(flash(im, 0.85 * max(0, 1 - di / 0.08)), 20 * k)
        if t < IMPACT_T:
            im = words(im, [(0.1, "WAIT"), (0.45, "WAIT FOR IT...")], lt, 420)
            if src >= SLOW0:  # slow-mo badge
                im = cap(im, "0.3x", SH - 470, 1, size=70, fill=(255, 255, 255))
        else:
            im = sticker(im, di + 0.001, cy=380)
        return im
    if t < E1:  # AFTER 1: facepalm, hard cut with punch
        lt = t - D1
        im = zoom(bag_video(AFTER_SRC + lt), 1.22 - 0.22 * ease_out(lt / 0.25), cy=SH * 0.4)
        if lt < 0.1:
            im = flash(im, 0.7 * (1 - lt / 0.1))
        return words(im, [(0.05, "HE"), (0.3, "DID NOT"), (0.65, "JUMP IT.")], lt, 1350)
    if t < F1:  # AFTER 2: head-shake close-up (real motion) + meter
        lt = t - E1
        im = bag_video(AFTER_SRC + (E1 - D1) + lt)
        if lt < 0.12:
            im = rgb(im, 20 * (1 - lt / 0.12))
        im = meter(im, max(0, (lt - 0.2) / 0.7), t)
        if 0.9 < lt < 1.05:
            im = flash(im, 0.5, RED)
        return im
    # LOOP TAIL: glitch back into the flash-forward frame
    p = (t - F1) / (TOTAL - F1)
    im = vhs(creek(PEAK), t)
    return flash(im, 1 - p)


# ---------------- sound ----------------
def slide_whistle(d=0.9, f0=1800, f1=350):
    tt = sfx.t(d); f = f0 * (f1 / f0) ** (tt / d) * (1 + 0.02 * np.sin(2 * np.pi * 6 * tt))
    x = np.sin(2 * np.pi * np.cumsum(f) / sfx.SR) + 0.15 * sfx.rng.standard_normal(len(tt)) * 0.2
    return x * np.minimum(tt / 0.03, 1) * np.minimum((d - tt) / 0.05, 1) * 0.5


def rewind_tape(d=0.4):
    tt = sfx.t(d); f = 300 + 2600 * (tt / d) ** 1.5
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / sfx.SR)) * 0.25 + sfx.hp_fast(sfx.rng.standard_normal(len(tt)), 3000) * 0.3
    return x * (np.floor(tt * 40) % 2 * 0.5 + 0.5)


def scratch(d=0.35):
    tt = sfx.t(d); f = 900 * np.abs(np.sin(2 * np.pi * 3 * tt)) + 100
    x = sfx.lp_fast(sfx.rng.standard_normal(len(tt)), 2500) * np.sin(2 * np.pi * np.cumsum(f) / sfx.SR)
    return x / (np.abs(x).max() + 1e-9) * np.exp(-tt * 4)


def bonk():
    tt = sfx.t(0.35); f = 520 * np.exp(-tt * 3)
    return np.sin(2 * np.pi * np.cumsum(f) / sfx.SR) * np.exp(-tt * 12)


def build_audio():
    SR = sfx.SR; mx = sfx.Mix(TOTAL)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "montage.mp4", "-f", "s16le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    ma = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
    # flash-forward: splash audio + impact
    mx.add(ma[int(PEAK * SR): int((PEAK + A1) * SR)], 0, 1.0); mx.add(sfx.boom(1.0)[: int(0.6 * SR)], 0, 0.8); mx.add(sfx.kick(), 0, 0.7)
    mx.add(rewind_tape(B1 - A1), A1, 0.55)
    mx.add(scratch(), B1 - 0.05, 0.35)
    fb = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(BEFORE_SRC), "-t", str(C1 - B1), "-i", "finale.mp4", "-f", "s16le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    mx.add(np.frombuffer(fb, np.int16).reshape(-1, 2).astype(np.float32) / 32768, B1, 1.3)
    mx.add(sfx.whoosh(0.3, rev=True), C1 - 0.3, 0.7)
    # the fail: realtime, then slowed (pitched down), then realtime
    mx.add(ma[int(RUN0 * SR): int(SLOW0 * SR)], C1, 0.9)
    seg = ma[int(SLOW0 * SR): int(SLOW1 * SR)]
    idx = (np.arange(int(D_SL * SR)) * SLOW).astype(int); mx.add(seg[np.minimum(idx, len(seg) - 1)], C1 + D_RT1, 0.85)
    mx.add(ma[int(SLOW1 * SR): int(END_SRC * SR)], C1 + D_RT1 + D_SL, 0.9)
    mx.add(slide_whistle(IMPACT_T - (C1 + D_RT1) - 0.05), C1 + D_RT1, 0.45)
    mx.add(sfx.boom(1.6), IMPACT_T, 0.9); mx.add(sfx.kick(0.5, 120, 38), IMPACT_T, 0.9)
    # after
    mx.add(scratch(0.3), D1 - 0.02, 0.5); mx.add(bonk(), D1 + 0.02, 0.6)
    for k, w in enumerate([]):
        mx.add(sfx.tick(), D1 + w, 0.5)
    fa = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(AFTER_SRC), "-t", "3.2", "-i", "finale.mp4", "-f", "s16le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    mx.add(np.frombuffer(fa, np.int16).reshape(-1, 2).astype(np.float32) / 32768, D1, 1.3)
    mx.add(sfx.braam(1.6, 49), E1 + 0.9, 0.6)
    mx.add(sfx.glitch(0.3), F1, 0.5)
    buf = mx.buf[: int(TOTAL * SR)]
    buf = np.tanh(buf / (np.abs(buf).max() + 1e-9) * 1.4) / np.tanh(1.4)
    open("short_v3.raw", "wb").write((buf * 32767 * 0.9).astype(np.int16).tobytes())


if __name__ == "__main__":
    if "--preview" in sys.argv:
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(x).resize((270, 480)) for x in ts]
        s = Image.new("RGB", (280 * len(ims), 480), "gray")
        for i, x in enumerate(ims): s.paste(x, (i * 280, 0))
        s.save("v3_prev.jpg"); sys.exit()
    build_audio()
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}", "-r", str(FPS),
                          "-i", "-", "-f", "s16le", "-ar", str(sfx.SR), "-ac", "2", "-i", "short_v3.raw",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                          "-movflags", "+faststart", "-shortest", f"{OUT}/instant_regrets_short_v3.mp4"], stdin=subprocess.PIPE)
    for fi in range(n):
        p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait(); print("done")

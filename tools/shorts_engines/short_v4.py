"""Short v4 — no text, no stickers. Modern motion design: impact frames, shockwave distortion,
radial zoom blur, whip motion blur, bloom, light leaks, scrub bar, viewfinder brackets, glow gauge."""
import math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops
import short_v3 as S
from short_v3 import SW, SH, FPS, creek, bag_video, zoom, rgb, flash, ease_in, ease_out, overshoot, sfx
from fx import RED

OUT = "/home/user/agents-in-sdlc/deliverables/shorts_v3/instant_regrets_short_v4.mp4"
Y, X = np.mgrid[0:SH, 0:SW].astype(np.float32)


# ---------------- modern FX ----------------
def radial_blur(im, amt, cx=SW / 2, cy=SH / 2, n=6):
    if amt <= 0.003:
        return im
    acc = np.zeros((SH, SW, 3), np.float32)
    for k in range(n):
        acc += np.asarray(zoom(im, 1 + amt * k / (n - 1), cx, cy), np.float32)
    return Image.fromarray((acc / n).astype(np.uint8))


def whip(im, amt, horizontal=True, n=7):
    """directional motion blur + offset (whip-pan)"""
    if amt <= 0.5:
        return im
    a = np.asarray(im, np.float32); acc = np.zeros_like(a)
    for k in range(n):
        acc += np.roll(a, int(amt * (k / (n - 1) - 0.5)), axis=1 if horizontal else 0)
    return Image.fromarray((acc / n).astype(np.uint8))


def shockwave(im, cx, cy, r, width=90, strength=38):
    """refractive ring distortion expanding from the impact"""
    if r <= 0:
        return im
    dx, dy = X - cx, Y - cy
    d = np.sqrt(dx * dx + dy * dy) + 1e-6
    band = np.exp(-((d - r) / width) ** 2)
    off = strength * band * np.sin((d - r) / width * math.pi)
    sx = np.clip(X + dx / d * off, 0, SW - 1).astype(np.int32)
    sy = np.clip(Y + dy / d * off, 0, SH - 1).astype(np.int32)
    a = np.asarray(im)[sy, sx].astype(np.float32)
    a += (band * 40)[..., None]  # bright rim on the wave front
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def impact_frame(im, k):
    """anime-style impact frame: k=0 inverted b/w, k=1 hard b/w"""
    g = np.asarray(im.convert("L"), np.float32)
    bw = (g > np.percentile(g, 55)).astype(np.float32) * 255
    if k == 0:
        bw = 255 - bw
    return Image.fromarray(bw.astype(np.uint8)).convert("RGB")


def bloom(im, amt):
    if amt <= 0:
        return im
    a = np.asarray(im, np.float32)
    hi = np.clip(a - 170, 0, 255) * 2.2
    b = np.asarray(Image.fromarray(hi.astype(np.uint8)).filter(ImageFilter.GaussianBlur(40)), np.float32)
    return Image.fromarray(np.clip(a + b * amt, 0, 255).astype(np.uint8))


def light_leak(im, t, amt=0.35, hue=(255, 140, 60)):
    cx = SW * (0.15 + 0.7 * (0.5 + 0.5 * math.sin(t * 1.3)))
    cy = SH * (0.2 + 0.25 * math.cos(t * 0.9))
    m = np.exp(-(((X - cx) / 700) ** 2 + ((Y - cy) / 900) ** 2)) * amt
    a = np.asarray(im, np.float32)
    col = np.array(hue, np.float32)
    a = 255 - (255 - a) * (1 - m[..., None] * col / 255)  # screen blend
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


_g = [np.random.default_rng(i).normal(0, 9, (SH // 2, SW // 2)).astype(np.float32) for i in range(6)]


def grain(im, t):
    n = np.repeat(np.repeat(_g[int(t * FPS) % 6], 2, 0), 2, 1)[..., None]
    return Image.fromarray(np.clip(np.asarray(im, np.float32) + n, 0, 255).astype(np.uint8))


def brackets(im, p=1.0, col=(255, 255, 255)):
    """thin viewfinder corners that snap in"""
    d = ImageDraw.Draw(im)
    m = int(70 + 60 * (1 - ease_out(p))); L, w = 90, 6
    for (x, y, sx, sy) in [(m, m + 120, 1, 1), (SW - m, m + 120, -1, 1), (m, SH - m - 260, 1, -1), (SW - m, SH - m - 260, -1, -1)]:
        d.line([(x, y), (x + sx * L, y)], fill=col, width=w); d.line([(x, y), (x, y + sy * L)], fill=col, width=w)
    return im


def rec_dot(im, t):
    if int(t * 2.5) % 2 == 0:
        ImageDraw.Draw(im).ellipse([SW - 175, 230, SW - 145, 260], fill=RED)
    return im


def scrub_bar(im, pos):
    """minimal timeline scrubber: thin line + glowing playhead"""
    y = SH - 300; x0, x1 = 120, SW - 120
    ov = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle([x0, y - 3, x1, y + 3], 3, fill=(255, 255, 255, 90))
    px = x0 + (x1 - x0) * pos
    d.rounded_rectangle([x0, y - 3, px, y + 3], 3, fill=(255, 255, 255, 230))
    glow = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([px - 30, y - 30, px + 30, y + 30], fill=(255, 255, 255, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    d.ellipse([px - 14, y - 14, px + 14, y + 14], fill=(255, 255, 255, 255))
    im = im.convert("RGBA"); im.alpha_composite(glow); im.alpha_composite(ov); return im.convert("RGB")


def gauge(im, p, t, cy=SH - 520, r=190):
    """glowing arc gauge (no text) filling yellow->red; pulses at max"""
    cx = SW / 2
    ov = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    box = [cx - r, cy - r, cx + r, cy + r]
    def arc(a0, a1, col, w=22):  # PIL arcs need angles inside 0..360
        if a1 <= 360:
            d.arc(box, a0, a1, fill=col, width=w)
        elif a0 >= 360:
            d.arc(box, a0 - 360, a1 - 360, fill=col, width=w)
        else:
            d.arc(box, a0, 360, fill=col, width=w); d.arc(box, 0, a1 - 360, fill=col, width=w)
    arc(150, 390, (255, 255, 255, 70))
    p = max(0, min(1, p))
    end = 150 + 240 * ease_out(p)
    steps = 40
    for k in range(steps):
        a0 = 150 + (end - 150) * k / steps; a1 = 150 + (end - 150) * (k + 1) / steps
        f = (a0 - 150) / 240
        col = (255, int(220 - 190 * f), int(40 * (1 - f)), 255)
        arc(a0, a1 + 0.6, col)
    # needle dot at the tip
    ang = math.radians(end)
    tx, ty = cx + r * math.cos(ang), cy + r * math.sin(ang)
    d.ellipse([tx - 16, ty - 16, tx + 16, ty + 16], fill=(255, 255, 255, 255))
    glow = ov.filter(ImageFilter.GaussianBlur(22))
    im = im.convert("RGBA")
    pulse = 1 + (0.6 * (0.5 + 0.5 * math.sin(t * 18)) if p >= 1 else 0)
    for _ in range(int(1 + pulse)):
        im.alpha_composite(glow)
    im.alpha_composite(ov)
    return im.convert("RGB")


def vignette(im, s=0.45):
    v = 1 - s * (((X - SW / 2) / (SW / 2)) ** 2 + ((Y - SH / 2) / (SH / 2)) ** 2) / 2
    return Image.fromarray((np.asarray(im, np.float32) * v[..., None]).astype(np.uint8))


# ---------------- timeline (same beats as v3) ----------------
A1, B1, C1, D1, E1, F1, TOTAL = S.A1, S.B1, S.C1, S.D1, S.E1, S.F1, S.TOTAL
IMPACT_T, PEAK, RUN0 = S.IMPACT_T, S.PEAK, S.RUN0
SPLASH = (SW * 0.5, SH * 0.42)


def frame(t):
    if t < A1:  # HOOK: impact frames -> shockwave on the splash peak
        f = int(t * FPS)
        base = creek(PEAK)
        if f < 2:
            return impact_frame(base, f)
        p = (t - 2 / FPS) / (A1 - 2 / FPS)
        im = zoom(base, 1.2 - 0.14 * ease_out(p), dx=22 * (1 - p) * math.sin(t * 90), dy=16 * (1 - p) * math.cos(t * 70))
        im = radial_blur(im, 0.03 * (1 - p), *SPLASH)
        im = shockwave(im, *SPLASH, r=200 + 1400 * ease_out(p))
        im = bloom(im, 0.45 * (1 - p))
        return vignette(rgb(im, 10 * (1 - p)))
    if t < B1:  # REWIND: smooth reverse with motion trails + scrub bar
        p = (t - A1) / (B1 - A1)
        src = PEAK - (PEAK - RUN0) * ease_in(p)
        acc = np.zeros((SH, SW, 3), np.float32)
        for k in range(4):  # frame-blended trails
            acc += np.asarray(creek(src + 0.06 * k), np.float32)
        im = Image.fromarray((acc / 4).astype(np.uint8))
        im = ImageEnhance.Color(im).enhance(0.55)
        im = rgb(im, 8)
        im = scrub_bar(vignette(im), 0.9 - 0.75 * ease_in(p))
        return im
    if t < C1:  # BEFORE: paper bag video, viewfinder look, whip in
        lt = t - B1
        im = bag_video(S.BEFORE_SRC + lt)
        if lt < 0.16:
            im = whip(im, 260 * (1 - lt / 0.16))
        im = light_leak(im, t, 0.22)
        im = brackets(vignette(im, 0.3), min(1, lt / 0.25))
        im = rec_dot(im, t)
        zt = t - (C1 - 0.3)  # dive through the eye hole
        if zt > 0:
            q = ease_in(zt / 0.3)
            im = zoom(im, 1 + 14 * q, *S.EYE)
            im = radial_blur(im, 0.25 * q, *S.EYE)
            im = flash(im, max(0, (q - 0.6) / 0.4), (0, 0, 0))
        return grain(im, t)
    if t < D1:  # THE FAIL
        lt = t - C1
        src = S.fail_src(t)
        im = creek(src)
        if lt < 0.2:  # emerge from black with radial blur
            k = 1 - lt / 0.2
            im = radial_blur(zoom(im, 1 + 0.3 * k), 0.2 * k)
            im = flash(im, k, (0, 0, 0))
        slow = S.SLOW0 <= src < S.SLOW1 and t < IMPACT_T
        if slow:  # slow-mo: cinematic bars slide in + cool desaturate
            k = min(1, (t - (C1 + S.D_RT1)) / 0.25)
            im = ImageEnhance.Color(im).enhance(1 - 0.35 * k)
            d = ImageDraw.Draw(im); bh = int(150 * ease_out(k))
            d.rectangle([0, 0, SW, bh], fill=(0, 0, 0)); d.rectangle([0, SH - bh, SW, SH], fill=(0, 0, 0))
        di = t - IMPACT_T
        if 0 <= di < 2 / FPS:
            return impact_frame(im, int(di * FPS))
        if 0 <= di < 0.6:
            k = 1 - di / 0.6
            im = zoom(im, 1 + 0.16 * k, dx=30 * k * math.sin(di * 95), dy=24 * k * math.cos(di * 80))
            im = shockwave(im, *SPLASH, r=150 + 1500 * ease_out(di / 0.6))
            im = bloom(im, 0.9 * k)
            im = rgb(im, 18 * k)
        if D1 - t < 0.12:  # whip out
            im = whip(im, 300 * (1 - (D1 - t) / 0.12))
        return grain(vignette(im, 0.35), t)
    if t < F1:  # AFTER: head-shake video + glow gauge
        lt = t - D1
        im = bag_video(S.AFTER_SRC + lt)
        if lt < 0.14:
            im = whip(im, 300 * (1 - lt / 0.14))
        im = light_leak(im, t, 0.18, (255, 90, 70))
        im = vignette(im, 0.35)
        im = brackets(im, min(1, lt / 0.25))
        im = rec_dot(im, t)
        gp = (lt - 0.5) / 1.6
        if gp > 0:
            im = gauge(im, gp, t)
        if 2.15 < lt < 2.3:  # red pulse when it maxes
            im = flash(im, 0.35, RED)
        return grain(im, t)
    # LOOP: radial-blur dive back to the splash peak
    p = (t - F1) / (TOTAL - F1)
    im = radial_blur(creek(PEAK), 0.3 * (1 - p), *SPLASH)
    return flash(im, 1 - p)


def build_audio():
    S.build_audio()  # v3 bed (diegetic, rewind tape, whistle, booms)
    SR = sfx.SR
    base = np.frombuffer(open("short_v3.raw", "rb").read(), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    mx = sfx.Mix(TOTAL); mx.add(base, 0, 1.0)
    mx.add(sfx.whoosh(0.3), B1 - 0.15, 0.5)       # whip into bag
    mx.add(sfx.whoosh(0.3), D1 - 0.15, 0.5)       # whip out of fail
    mx.add(sfx.riser(0.3), C1 - 0.3, 0.4)         # eye-hole dive
    mx.add(sfx.boom(1.4), IMPACT_T + 0.02, 0.5)   # shockwave thump
    mx.add(sfx.riser(1.4), D1 + 0.7, 0.3)         # gauge fill
    buf = mx.buf[: int(TOTAL * SR)]
    buf = np.tanh(buf / (np.abs(buf).max() + 1e-9) * 1.3) / np.tanh(1.3)
    open("short_v4.raw", "wb").write((buf * 32767 * 0.9).astype(np.int16).tobytes())


if __name__ == "__main__":
    if "--preview" in sys.argv:
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(x).resize((270, 480)) for x in ts]
        s = Image.new("RGB", (280 * len(ims), 480), "gray")
        for i, x in enumerate(ims): s.paste(x, (i * 280, 0))
        s.save("v4_prev.jpg"); sys.exit()
    build_audio()
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}", "-r", str(FPS),
                          "-i", "-", "-f", "s16le", "-ar", str(sfx.SR), "-ac", "2", "-i", "short_v4.raw",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                          "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
    for fi in range(n):
        p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait(); print("done")

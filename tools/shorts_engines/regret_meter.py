"""Per-Short regret meter v2 — sleek HUD: big count-up score, ultra-thin gradient track with glowing knob,
fine ticks, tier pill pop + ring burst on the final clap. No card; soft bottom fade for legibility."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fx import font, POPX, POPB, POPM, ease_out, overshoot

SW, SH = 1080, 1920
X0, X1 = 110, 970          # track span
TY = 1515                  # track centre y
NUM_Y = 1440               # score baseline area
STOPS = [(0.0, (52, 211, 153)), (0.45, (250, 204, 21)), (0.7, (251, 146, 60)), (1.0, (239, 68, 68))]
Y, X = np.mgrid[0:SH, 0:SW].astype(np.float32)
_fade = np.clip((Y - 1260) / 300, 0, 1) ** 1.4 * 0.6
_fade[Y > 1600] *= np.clip(1 - (Y[Y > 1600] - 1600) / 200, 0.4, 1)


def grad(u):
    u = float(np.clip(u, 0, 1))
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if u <= b:
            k = (u - a) / (b - a)
            return tuple(int(ca[i] + (cb[i] - ca[i]) * k) for i in range(3))
    return STOPS[-1][1]


def tracked(d, xy, s, f, fill, track):
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill); x += f.getlength(ch) + track
    return x


def tracked_len(s, f, track):
    return sum(f.getlength(ch) for ch in s) + track * (len(s) - 1)


def draw(im, rating, tier, p, t, slam_dt=None):
    if p <= 0 and slam_dt is None:
        return im
    a = min(1.0, max(p, 0) * 5) if slam_dt is None else 1.0
    lvl = rating / 10 * min(1, max(p, 0)) if slam_dt is None else rating / 10
    # soft bottom fade (no card)
    arr = np.asarray(im, np.float32) * (1 - _fade[..., None] * a)
    out = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    gl = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    col = grad(lvl)
    # label
    tracked(d, (X0, NUM_Y - 70), "REGRET LEVEL", font(POPB, 24), (255, 255, 255, int(170 * a)), 6)
    # big score with count-up
    num = str(int(math.floor(lvl * 10 + 1e-6))) if slam_dt is None else str(rating)
    pulse = 1 + (0.12 * max(0, 1 - slam_dt / 0.25) if slam_dt is not None else 0)
    fN = font(POPX, int(118 * pulse)); fD = font(POPM, 42)
    nb = fN.getbbox(num)
    d.text((X0 - nb[0], NUM_Y - 30 - nb[1] - (nb[3] - nb[1]) * (pulse - 1) / 2), num, font=fN,
           fill=(255, 255, 255, int(255 * a)) if slam_dt is None else col + (255,))
    d.text((X0 + nb[2] - nb[0] + 10, NUM_Y + 30), "/10", font=fD, fill=(255, 255, 255, int(150 * a)))
    # track + ticks
    d.rounded_rectangle([X0, TY - 5, X1, TY + 5], 5, fill=(255, 255, 255, int(45 * a)))
    for i in range(11):
        x = X0 + (X1 - X0) * i / 10
        d.ellipse([x - 2.5, TY + 20, x + 2.5, TY + 25], fill=(255, 255, 255, int((150 if i <= lvl * 10 + 1e-6 else 60) * a)))
    # gradient fill (drawn as thin slices)
    xe = X0 + (X1 - X0) * lvl
    step = 6
    for x in range(X0, int(xe), step):
        c = grad((x - X0) / (X1 - X0))
        d.rectangle([x, TY - 5, min(x + step, xe), TY + 5], fill=c + (int(255 * a),))
        g.rectangle([x, TY - 9, min(x + step, xe), TY + 9], fill=c + (int(200 * a),))
    if xe > X0 + 5:  # rounded cap
        d.ellipse([X0 - 5, TY - 5, X0 + 5, TY + 5], fill=grad(0) + (int(255 * a),))
    # knob with glow
    g.ellipse([xe - 26, TY - 26, xe + 26, TY + 26], fill=col + (int(220 * a),))
    d.ellipse([xe - 13, TY - 13, xe + 13, TY + 13], fill=(255, 255, 255, int(255 * a)))
    d.ellipse([xe - 7, TY - 7, xe + 7, TY + 7], fill=col + (int(255 * a),))
    # slam: ring burst from knob + tier pill pop
    if slam_dt is not None:
        r = 20 + 220 * ease_out(min(1, slam_dt / 0.6)); ra = max(0, 1 - slam_dt / 0.6)
        g.ellipse([xe - r, TY - r, xe + r, TY + r], outline=col + (int(255 * ra),), width=6)
        q = overshoot(min(1, slam_dt / 0.22))
        fT = font(POPB, 34); tw = tracked_len(tier, fT, 4)
        pw, ph = tw + 56, 64
        cx, cy = X1 - pw / 2, NUM_Y + 10
        pill = Image.new("RGBA", (int(pw) + 40, ph + 40), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
        pd.rounded_rectangle([20, 20, 20 + pw, 20 + ph], ph // 2, fill=col + (235,))
        tb = fT.getbbox(tier)
        tracked(pd, (20 + 28, 20 + ph / 2 - (tb[3] + tb[1]) / 2), tier, fT, (255, 255, 255, 255), 4)
        s = max(0.05, q)
        pill = pill.resize((max(1, int(pill.width * s)), max(1, int(pill.height * s))), Image.BICUBIC)
        pglow = pill.filter(ImageFilter.GaussianBlur(18))
        px, py = int(cx - pill.width / 2), int(cy - pill.height / 2)
        gl.alpha_composite(pglow, (px, py)); ov.alpha_composite(pill, (px, py))
    out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(12)))
    out.alpha_composite(ov)
    return out.convert("RGB")

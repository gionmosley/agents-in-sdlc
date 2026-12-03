"""Shorts covers v2 (1080x1920): clean Paper Bag cutouts (clap / facepalm / can't watch), bold headlines,
rating badge, logo, and 5 scene designs inspired by the channel's thumbnails:
explosion · control room · cinema · close-up · impact photo."""
import io, math, os, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
import thumbs_shorts as T

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "thumbs_src")
OUT = "/home/user/agents-in-sdlc/deliverables/shorts_thumbnails"
FONTS = os.path.join(HERE, "trailer", "fonts")
LOGO_W = os.path.join(HERE, "trailer", "logo_word_white.png")
LOGO_B = os.path.join(HERE, "trailer", "logo_word_black.png")
W, H = 1080, 1920
YEL = (255, 222, 0)
UP = os.path.join(HERE, "uploads")
CLIPS = {"skatepark": f"{UP}/clipC.mp4", "seltzer": f"{UP}/clipD.mp4", "knicks": f"{UP}/clipB.mp4",
         "banner": f"{UP}/clipA.mp4", "creek": os.path.join(HERE, "trailer", "montage.mp4")}

CFG = {
    "skatepark": dict(rating=7, tier="YIKES", accent=(251, 146, 60), hero=5.1, circ=(0.6, 0.3),
                      mon=[3.8, 4.4, 4.8, 4.95, 5.05, 5.15, 5.3, 5.5, 6.2, 6.9, 7.6, 8.4],
                      heads=["CONCRETE|WON", "THE BOARD|LEFT THE CHAT", "I CAN'T|WATCH THIS", "SKILL:|LOADING...", "0/10|LANDING"]),
    "seltzer": dict(rating=5, tier="SOAKED", accent=(34, 190, 230), hero=3.9, circ=(0.72, 0.35), fit="blur",
                    mon=[1.0, 2.0, 2.8, 3.3, 3.6, 3.75, 3.9, 4.1, 4.5, 5.5, 7.0, 8.0],
                    heads=["SHE GOT|SOAKED", "HYDRATION|LEVEL: MAX", "DON'T|OPEN IT", "FRIENDSHIP|OVER?", "100 TIMES?|NOPE."]),
    "knicks": dict(rating=9, tier="CATASTROPHIC", accent=(245, 132, 38), hero=2.6, circ=(0.52, 0.47),
                   mon=[0.5, 1.2, 1.8, 2.2, 2.5, 2.7, 2.85, 2.95, 3.3, 5.0, 6.5, 8.0],
                   heads=["HE FELL FOR|HIS TEAM", "GRIP|STRENGTH: 0", "DON'T|LET GO", "LITERALLY|FELL", "10/10|NO NOTES"]),
    "banner": dict(rating=6, tier="PAINFUL", accent=(220, 40, 50), hero=4.0, circ=(0.5, 0.62),
                   mon=[1.0, 2.0, 2.8, 3.2, 3.5, 3.8, 3.95, 4.1, 4.4, 5.0, 6.0, 7.5],
                   heads=["THE BANNER|WON", "WHAT COULD|GO WRONG?", "I CAN'T|WATCH THIS", "BIG ENTRANCE|FAIL", "BEST PLAY|OF THE SEASON"]),
    "creek": dict(rating=8, tier="BRUTAL", accent=(150, 100, 60), hero=12.65, circ=(0.45, 0.42),
                  mon=[11.95, 12.2, 12.4, 12.55, 12.7, 12.85, 13.0, 13.15, 13.4, 13.7, 14.0, 14.3],
                  heads=["HE DIDN'T|MAKE IT", "GRAVITY:|UNDEFEATED", "DON'T|JUMP", "MUD 1|KEVIN 0", "TRUST YOUR|LEGS?"]),
}


# ---------------- sources ----------------
def grab(name, t, size=None, fit="cover"):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", CLIPS[name], "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                         capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.1); im = ImageEnhance.Color(im).enhance(1.15)
    if size:
        im = cover(im, size)
    return im.filter(ImageFilter.UnsharpMask(2, 60, 2))


def cover(im, size, c=(0.5, 0.5)):
    w, h = size; r = w / h
    if im.width / im.height > r:
        nw = int(im.height * r); x0 = int(np.clip(c[0] * im.width - nw / 2, 0, im.width - nw)); im = im.crop((x0, 0, x0 + nw, im.height))
    else:
        nh = int(im.width / r); y0 = int(np.clip(c[1] * im.height - nh / 2, 0, im.height - nh)); im = im.crop((0, y0, im.width, y0 + nh))
    return im.resize(size, Image.LANCZOS)


def pose(p):
    return Image.open(os.path.join(SRC, f"v2_{p}.png")).convert("RGBA")


# ---------------- design elements ----------------
def font(sz):
    return ImageFont.truetype(os.path.join(FONTS, "Anton-Regular.ttf"), sz)


def headline(c, text, cy, max_w=980, size=190, rot=-3):
    """two-line punch headline: line 1 white w/ heavy stroke, line 2 black on yellow slab"""
    l1, l2 = text.split("|")
    lay = Image.new("RGBA", (W, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    def fit(s, sz):
        while font(sz).getlength(s) > max_w and sz > 60: sz -= 6
        return font(sz)
    f1, f2 = fit(l1, size), fit(l2, int(size * 1.05))
    b1 = d.textbbox((0, 0), l1, font=f1, stroke_width=14); b2 = d.textbbox((0, 0), l2, font=f2)
    y1 = 40; y2 = y1 + (b1[3] - b1[1]) + 10
    x1 = W / 2 - (b1[2] - b1[0]) / 2 - b1[0]
    d.text((x1 + 8, y1 - b1[1] + 12), l1, font=f1, fill=(0, 0, 0, 140), stroke_width=14, stroke_fill=(0, 0, 0, 140))
    d.text((x1, y1 - b1[1]), l1, font=f1, fill=(255, 255, 255, 255), stroke_width=14, stroke_fill=(0, 0, 0, 255))
    tw = b2[2] - b2[0]; th = b2[3] - b2[1]; x2 = W / 2 - tw / 2
    d.rectangle([x2 - 30 + 10, y2 + 12, x2 + tw + 30 + 10, y2 + th + 50 + 12], fill=(0, 0, 0, 150))
    d.rectangle([x2 - 30, y2, x2 + tw + 30, y2 + th + 50], fill=YEL + (255,))
    d.text((x2 - b2[0], y2 + 25 - b2[1]), l2, font=f2, fill=(10, 10, 10, 255))
    lay = lay.rotate(rot, Image.BICUBIC, center=(W / 2, 300))
    c.alpha_composite(lay, (0, int(cy - 300)))
    return c


def badge(c, rating, tier, accent, cx, cy, rot=8):
    f1, f2 = font(120), font(46)
    w = 330; h = 250
    lay = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], 34, fill=(15, 15, 15, 235), outline=accent + (255,), width=8)
    s = f"{rating}/10"; tw = f1.getlength(s); d.text((20 + w / 2 - tw / 2, 28), s, font=f1, fill=accent + (255,))
    lab = "REGRET LEVEL"; d.text((20 + w / 2 - font(30).getlength(lab) / 2, 168), lab, font=font(30), fill=(255, 255, 255, 200))
    tw2 = f2.getlength(tier); d.text((20 + w / 2 - tw2 / 2, 205), tier, font=f2, fill=(255, 255, 255, 255))
    lay = lay.rotate(rot, Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); sh.putalpha(lay.split()[3].point(lambda v: int(v * 0.4))); sh = sh.filter(ImageFilter.GaussianBlur(16))
    c.alpha_composite(sh, (int(cx - lay.width / 2 + 10), int(cy - lay.height / 2 + 18)))
    c.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))
    return c


def logo(c, cx, cy, w=430, dark=False):
    lg = Image.open(LOGO_B if dark else LOGO_W).convert("RGBA")
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    if not dark:
        sh = Image.new("RGBA", lg.size, (0, 0, 0, 0)); sh.putalpha(lg.split()[3].point(lambda v: int(v * 0.5))); sh = sh.filter(ImageFilter.GaussianBlur(8))
        c.alpha_composite(sh, (int(cx - w / 2 + 4), int(cy - lg.height / 2 + 6)))
    c.alpha_composite(lg, (int(cx - w / 2), int(cy - lg.height / 2)))
    return c


def sunburst(c, cx, cy, col, alpha=0.18, n=22):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); R = 2200
    for k in range(n):
        a0 = 2 * math.pi * k / n; a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=col + (int(255 * alpha),))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([cx - 520, cy - 520, cx + 520, cy + 520], fill=col + (90,))
    c.alpha_composite(g.filter(ImageFilter.GaussianBlur(120))); c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))
    return c


def circle_arrow(c, x, y, r, arrow_from):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([x - r, y - r * 0.85, x + r, y + r * 0.85], outline=(235, 28, 36, 255), width=16)
    ax, ay = arrow_from; ang = math.atan2(y - ay, x - ax); ex, ey = x - math.cos(ang) * (r + 20), y - math.sin(ang) * (r * 0.85 + 20)
    d.line([(ax, ay), (ex, ey)], fill=(235, 28, 36, 255), width=22)
    L = 80; d.polygon([(ex, ey), (ex - L * math.cos(ang - 0.5), ey - L * math.sin(ang - 0.5)), (ex - L * math.cos(ang + 0.5), ey - L * math.sin(ang + 0.5))], fill=(235, 28, 36, 255))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(lay.split()[3].point(lambda v: int(v * 0.35)))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (6, 10)); c.alpha_composite(lay)
    return c


def put_pose(c, p, scale=0.9, cx=W / 2, bottom=H + 60, tint=None, top=None):
    g = pose(p)
    bb_top = g.getbbox()[1]
    g = g.resize((int(g.width * scale), int(g.height * scale)), Image.LANCZOS)
    if top is not None:  # place so the top of his head sits at `top`
        bottom = top - bb_top * scale + g.height
    if tint:  # coloured rim light from one side
        a = np.asarray(g, np.float32); al = a[..., 3] / 255
        edge = al - np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(15)), np.float32) / 255
        edge = np.asarray(Image.fromarray((np.clip(edge, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32)[..., None] / 255
        for col, side in tint:
            xs = np.linspace(1, 0, g.width) if side == "l" else np.linspace(0, 1, g.width)
            k = edge * xs[None, :, None] * 1.6
            a[..., :3] = a[..., :3] * (1 - k) + np.array(col, np.float32) * k
        g = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    c.alpha_composite(g, (int(cx - g.width / 2), int(bottom - g.height)))
    return c


def grade_dark(im, amt=0.55):
    return Image.fromarray((np.asarray(im, np.float32) * amt).astype(np.uint8))


def finish(c, name):
    im = c.convert("RGB"); im = ImageEnhance.Contrast(im).enhance(1.05)
    a = np.asarray(im, np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.25 * (((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / 2
    Image.fromarray((a * v[..., None]).clip(0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.2, 40, 2)).save(f"{OUT}/{name}.jpg", quality=93)
    print(name)


# ---------------- scenes ----------------
def s_explosion(n, cf):
    c = T.room(); sunburst(c, W / 2, 1150, cf["accent"], 0.13)
    c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 0)))
    T.place(c, T.card.__wrapped__(grab(n, cf["hero"]), 560, 420) if hasattr(T.card, "__wrapped__") else card_img(grab(n, cf["hero"]), 560, 420),
            W / 2 + 170, 760, rot=7, shadow=0.4)
    T.place(c, card_img(grab(n, cf["mon"][3]), 380, 300), 250, 870, rot=-9, shadow=0.35)
    T.shards(c, [(130, 640, 130), (960, 980, 120), (560, 990, 100)], 1)
    T.droplets(c, 40, (60, 560, 1040, 1150), cf["accent"], 3, (3, 12), streak=1, ang=30)
    put_pose(c, "clap", 0.78, top=1060)
    headline(c, cf["heads"][0], 340)
    badge(c, cf["rating"], cf["tier"], cf["accent"], 860, 1430, rot=9)
    logo(c, W / 2, H - 120, 400, dark=False)
    finish(c, f"{n}_1")


def card_img(im, w, h, border=18):
    im = cover(im, (w, h))
    c = Image.new("RGBA", (w + 2 * border, h + 2 * border), (250, 250, 248, 255)); c.paste(im, (border, border)); return c


def s_control(n, cf):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    bg = np.dstack([10 + 8 * (y / H), 16 + 14 * (y / H), 30 + 26 * (y / H)])
    c = Image.fromarray(bg.astype(np.uint8)).convert("RGBA")
    cols, rows = 3, 4; mw, mh = 300, 230; gx, gy = 28, 30; x0 = W - cols * (mw + gx) + 40; y0 = 560
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    k = 0
    for r in range(rows):
        for q in range(cols):
            mx, my = x0 + q * (mw + gx) - r * 18, y0 + r * (mh + gy)
            gd.rounded_rectangle([mx - 20, my - 20, mx + mw + 20, my + mh + 20], 18, fill=(40, 120, 255, 70))
            scr = grab(n, cf["mon"][k % len(cf["mon"])], (mw - 16, mh - 44)); k += 1
            mon = Image.new("RGBA", (mw, mh), (18, 26, 40, 255)); md = ImageDraw.Draw(mon)
            md.rectangle([0, 0, mw, 26], fill=(26, 40, 66, 255)); md.rectangle([8, 9, 70, 15], fill=(80, 130, 200, 255))
            md.ellipse([mw - 24, 8, mw - 12, 20], fill=(235, 40, 40, 255))
            mon.paste(ImageEnhance.Brightness(scr).enhance(0.92), (8, 34))
            md.rectangle([0, 0, mw - 1, mh - 1], outline=(60, 110, 190, 255), width=3)
            c.alpha_composite(mon, (mx, my))
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30))); c = Image.alpha_composite(Image.new("RGBA", (W, H)), c)
    put_pose(c, "facepalm", 0.9, cx=320, top=760, tint=[((230, 40, 40), "l"), ((80, 150, 255), "r")])
    headline(c, cf["heads"][1], 300)
    badge(c, cf["rating"], cf["tier"], cf["accent"], 860, 1530, rot=-7)
    logo(c, 770, H - 130, 400)
    finish(c, f"{n}_2")


def s_cinema(n, cf):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    c = Image.fromarray(np.dstack([8 + 0 * y, 9 + 0 * y, 14 + 0 * y]).astype(np.uint8)).convert("RGBA")
    sx0, sy0, sx1, sy1 = 50, 520, 1030, 1110
    scr = grab(n, cf["hero"], (sx1 - sx0, sy1 - sy0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).rectangle([sx0 - 40, sy0 - 40, sx1 + 40, sy1 + 80], fill=(200, 210, 230, 120))
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    c.paste(scr, (sx0, sy0))
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(beam)
    bd.polygon([(W / 2 - 30, 0), (W / 2 + 30, 0), (sx1 - 60, sy0 + 200), (sx0 + 60, sy0 + 200)], fill=(220, 235, 255, 55))
    c.alpha_composite(beam.filter(ImageFilter.GaussianBlur(26)))
    flare = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(flare).ellipse([W / 2 - 90, -90, W / 2 + 90, 90], fill=(255, 255, 255, 230))
    c.alpha_composite(flare.filter(ImageFilter.GaussianBlur(40)))
    sd = ImageDraw.Draw(c)  # seat rows
    for r, yy in enumerate([1250, 1420, 1600]):
        for q in range(-1, 6):
            xx = q * 210 + (r % 2) * 105
            sd.rounded_rectangle([xx, yy, xx + 180, yy + 230], 30, fill=(70 - r * 12, 12, 18, 255))
            sd.rounded_rectangle([xx + 10, yy + 10, xx + 170, yy + 60], 20, fill=(95 - r * 12, 20, 28, 255))
    put_pose(c, "cantwatch", 0.82, cx=W / 2 + 140, top=1130, tint=[((190, 210, 255), "l"), ((190, 210, 255), "r")])
    headline(c, cf["heads"][2], 250)
    badge(c, cf["rating"], cf["tier"], cf["accent"], 190, 1500, rot=-8)
    logo(c, 820, H - 110, 380)
    finish(c, f"{n}_3")


def s_closeup(n, cf):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    g = 30 + 150 * np.clip(y / H * 1.4 - 0.2, 0, 1)
    c = Image.fromarray(np.dstack([g, g, g + 4]).astype(np.uint8)).convert("RGBA")
    p = pose("facepalm"); p = p.resize((int(p.width * 1.75), int(p.height * 1.75)), Image.LANCZOS)
    c.alpha_composite(p, (int(W / 2 - p.width / 2 + 120), int(H - p.height + 900)))
    T.place(c, card_img(grab(n, cf["hero"]), 470, 360), 300, 1180, rot=-8, shadow=0.45)
    headline(c, cf["heads"][3], 330)
    badge(c, cf["rating"], cf["tier"], cf["accent"], 260, 1600, rot=6)
    logo(c, 300, H - 110, 400)
    finish(c, f"{n}_4")


def s_impact(n, cf):
    c = T.room(); sunburst(c, W / 2, 900, cf["accent"], 0.16)
    cw, ch = 900, 700
    T.place(c, card_img(grab(n, cf["hero"]), cw, ch), W / 2, 880, rot=-3, shadow=0.45)
    cx = W / 2 - cw / 2 + cf["circ"][0] * cw; cy = 880 - ch / 2 + cf["circ"][1] * ch
    circle_arrow(c, cx, cy, 120, (min(cx + 300, 980), cy + 360))
    put_pose(c, "clap", 0.68, cx=W / 2 - 150, top=1290)
    headline(c, cf["heads"][4], 290)
    badge(c, cf["rating"], cf["tier"], cf["accent"], 850, 1500, rot=10)
    logo(c, 820, H - 110, 380, dark=True)
    finish(c, f"{n}_5")


if __name__ == "__main__":
    import sys
    names = sys.argv[1:] or list(CFG)
    for n in names:
        cf = CFG[n]
        for f in (s_explosion, s_control, s_cinema, s_closeup, s_impact):
            f(n, cf)

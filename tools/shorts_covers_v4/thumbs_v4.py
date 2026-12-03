"""Shorts covers v4 — minimal / sleek / modern. 5 designs x 5 Shorts, 1080x1920."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont, ImageOps
import thumbs_v2 as V

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "trailer", "fonts")
OUT = "/home/user/agents-in-sdlc/deliverables/shorts_thumbnails"
W, H = 1080, 1920
INK, PAPER = (18, 18, 20), (244, 243, 239)

SH = {
    "skatepark": dict(acc=(255, 122, 40), line="concrete won.", tier="yikes", r=7, before=4.4, during=5.05, hero=5.1, after=6.6),
    "seltzer": dict(acc=(30, 170, 230), line="she got soaked.", tier="soaked", r=5, before=2.0, during=3.75, hero=3.85, after=6.5),
    "knicks": dict(acc=(36, 92, 210), line="he fell for his team.", tier="catastrophic", r=9, before=1.0, during=2.85, hero=2.6, after=6.5),
    "banner": dict(acc=(225, 45, 55), line="the banner won.", tier="painful", r=6, before=2.8, during=3.6, hero=4.0, after=5.5),
    "creek": dict(acc=(150, 104, 60), line="he didn't make it.", tier="brutal", r=8, before=12.2, during=12.75, hero=13.1, after=13.6),
}


def F(w, s):
    return ImageFont.truetype(os.path.join(FD, {"x": "Poppins-ExtraBold.ttf", "b": "Poppins-Bold.ttf", "m": "Poppins-Medium.ttf"}[w]), s)


def text(c, s, xy, f, fill, anchor="la", track=0, shadow=None):
    d = ImageDraw.Draw(c)
    if track:
        x, y = xy
        tw = sum(f.getlength(ch) for ch in s) + track * (len(s) - 1)
        if anchor[0] == "m": x -= tw / 2
        for ch in s:
            d.text((x, y), ch, font=f, fill=fill, anchor="l" + anchor[1]); x += f.getlength(ch) + track
        return
    if shadow:
        sh = Image.new("RGBA", c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0], xy[1] + 6), s, font=f, fill=shadow, anchor=anchor)
        c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def wrap_fit(s, f_name, max_w, size):
    while F(f_name, size).getlength(s) > max_w and size > 40:
        size -= 4
    return F(f_name, size)


def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255)
    im = im.convert("RGBA"); im.putalpha(m); return im


def drop(c, im, x, y, blur=40, alpha=90, dy=24):
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0))
    s = Image.new("RGBA", im.size, (0, 0, 0, 0)); s.putalpha(im.split()[3].point(lambda v: int(v * alpha / 255)))
    sh.alpha_composite(s, (int(x), int(y + dy))); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    c.alpha_composite(im, (int(x), int(y)))


def duotone(im, dark, light):
    g = np.asarray(ImageOps.autocontrast(im.convert("L"), cutoff=1), np.float32)[..., None] / 255
    d, l = np.array(dark, np.float32), np.array(light, np.float32)
    return Image.fromarray((d * (1 - g) + l * g).astype(np.uint8))


def logo(c, x, y, w=300, dark=True, anchor="m"):
    lg = Image.open(V.LOGO_B if dark else V.LOGO_W).convert("RGBA"); lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    x = x - w / 2 if anchor == "m" else x
    c.alpha_composite(lg, (int(x), int(y - lg.height / 2)))


def pill(c, s, cx, cy, bg, fg, f):
    tw = f.getlength(s); w, h = tw + 56, f.size + 34
    ImageDraw.Draw(c).rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], h / 2, fill=bg)
    text(c, s, (cx, cy + 2), f, fg, "mm")


def place_pose(c, p, scale, cx, top):
    g = V.pose(p); bb = g.getbbox()[1]
    g = g.resize((int(g.width * scale), int(g.height * scale)), Image.LANCZOS)
    c.alpha_composite(g, (int(cx - g.width / 2), int(top - bb * scale)))
    return g


def save(c, name):
    c.convert("RGB").filter(ImageFilter.UnsharpMask(1, 30, 2)).save(f"{OUT}/{name}.jpg", quality=94); print(name)


# 1 — duotone split
def d_split(n, s):
    c = Image.new("RGBA", (W, H), PAPER + (255,))
    ph = 1180
    im = duotone(V.grab(n, s["hero"], (W, ph)), (16, 16, 22), tuple(min(255, int(v * 0.35 + 170)) for v in s["acc"]))
    c.paste(im, (0, 0))
    yy = np.arange(ph, dtype=np.float32)[:, None, None]
    fade = np.zeros((ph, W, 4), np.uint8); fade[..., 3] = (np.clip(1 - yy / 520, 0, 1) ** 1.4 * 200)[..., 0]
    c.alpha_composite(Image.fromarray(fade), (0, 0))
    ImageDraw.Draw(c).rectangle([0, ph - 6, W, ph], fill=s["acc"])
    place_pose(c, "clap", 0.74, W / 2, 1010)
    text(c, "instant regret no. %02d" % (list(SH).index(n) + 1), (70, 110), F("b", 28), (255, 255, 255, 200), "lm", track=5)
    f = wrap_fit(s["line"], "x", 940, 104)
    text(c, s["line"], (70, 215), f, (255, 255, 255, 255), "lm", shadow=(0, 0, 0, 160))
    f2 = F("b", 34); pw = f2.getlength(f'{s["r"]}/10  {s["tier"]}') + 56
    pill(c, f'{s["r"]}/10  {s["tier"]}', 70 + pw / 2, 330, s["acc"] + (255,), (255, 255, 255), f2)
    save(c, f"{n}_1")


# 2 — big number
def d_number(n, s):
    acc = s["acc"]; c = Image.new("RGBA", (W, H), acc + (255,))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(1 - np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.55) / H) ** 2) * 1.2, 0, 1)[..., None]
    a = np.asarray(c, np.float32); a[..., :3] = a[..., :3] * (0.82 + 0.25 * g); c = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    dk = tuple(int(v * 0.72) for v in acc)
    text(c, str(s["r"]), (W / 2 + 10, 820), F("x", 1150), dk + (255,), "mm")
    place_pose(c, "facepalm", 0.74, W / 2, 1020)
    text(c, "regret level", (W / 2, 150), F("b", 34), (255, 255, 255, 220), "mm", track=8)
    text(c, s["tier"] + ".", (W / 2, 250), wrap_fit(s["tier"] + ".", "x", 960, 140), (255, 255, 255, 255), "mm")
    logo(c, W / 2, H - 110, 300, dark=False)
    save(c, f"{n}_2")


# 3 — floating card + peek
def d_card(n, s):
    c = Image.new("RGBA", (W, H), PAPER + (255,))
    f = wrap_fit(s["line"], "x", 900, 96)
    text(c, s["line"], (W / 2, 250), f, INK + (255,), "mm")
    text(c, f'regret {s["r"]}/10', (W / 2, 340), F("m", 36), s["acc"] + (255,), "mm", track=3)
    card = rounded(V.grab(n, s["hero"], (860, 760)), 44)
    drop(c, card, (W - 860) / 2, 450, blur=50, alpha=110)
    place_pose(c, "cantwatch", 0.8, W / 2, 1110)
    logo(c, W / 2, H - 100, 280, dark=True)
    save(c, f"{n}_3")


# 4 — spotlight + porthole
def d_spot(n, s):
    c = Image.new("RGBA", (W, H), (10, 10, 12, 255))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cone = np.clip(1 - np.abs(x - W / 2) / (120 + y * 0.32), 0, 1) * np.clip(y / 900, 0, 1) * 0.16
    pool = np.exp(-(((x - W / 2) / 420) ** 2 + ((y - 1760) / 120) ** 2)) * 0.35
    a = np.asarray(c, np.float32); a[..., :3] += (cone + pool)[..., None] * 255; c = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    D = 560; ring = Image.new("RGBA", (D + 24, D + 24), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring)
    rd.ellipse([0, 0, D + 23, D + 23], fill=s["acc"] + (255,))
    ph = V.grab(n, s["hero"], (D, D)); m = Image.new("L", (D, D), 0); ImageDraw.Draw(m).ellipse([0, 0, D - 1, D - 1], fill=255)
    ph = ph.convert("RGBA"); ph.putalpha(m); ring.alpha_composite(ph, (12, 12))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([W / 2 - 330, 300 - 30, W / 2 + 330, 300 + 630], fill=s["acc"] + (90,))
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
    c.alpha_composite(ring, (int(W / 2 - ring.width / 2), 300))
    place_pose(c, "facepalm", 0.72, W / 2, 1060)
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = np.asarray(shade).copy(); a[..., 3] = (np.clip((y - 1200) / 720, 0, 1) * 150).astype(np.uint8); c.alpha_composite(Image.fromarray(a))
    text(c, s["line"], (W / 2, 160), wrap_fit(s["line"], "x", 940, 90), (255, 255, 255, 255), "mm")
    text(c, f'{s["tier"]}  ·  {s["r"]}/10', (W / 2, 1010 - 0), F("b", 0 + 34), s["acc"] + (255,), "mm", track=6) if False else None
    pill(c, f'{s["r"]}/10  {s["tier"]}', W / 2, 950, s["acc"] + (255,), (255, 255, 255), F("b", 34))
    logo(c, W / 2, H - 100, 280, dark=False)
    save(c, f"{n}_4")


# 5 — before / during / regret strip
def d_strip(n, s):
    c = Image.new("RGBA", (W, H), PAPER + (255,))
    text(c, s["line"], (W / 2, 190), wrap_fit(s["line"], "x", 940, 88), INK + (255,), "mm")
    tw, th, gap, x0, y0 = 940, 470, 34, 70, 330
    labels = ["before", "during", "regret"]
    for i in range(3):
        yy = y0 + i * (th + gap)
        if i < 2:
            tile = V.grab(n, s["before"] if i == 0 else s["during"], (tw, th))
            if i == 0: tile = ImageEnhance.Color(tile).enhance(0.15)
        else:
            tile = Image.new("RGB", (tw, th), s["acc"])
            g = V.pose("clap"); bb = g.getbbox()
            g = g.crop((0, bb[1], g.width, bb[1] + int(th / 0.62))).resize((int(g.width * 0.62), th), Image.LANCZOS)
            tile = tile.convert("RGBA"); tile.alpha_composite(g, (int(tw / 2 - g.width / 2), 0))
        t = rounded(tile, 34); drop(c, t, x0, yy, blur=30, alpha=70, dy=14)
        f = F("b", 30); lw = f.getlength(labels[i]) + 44
        ImageDraw.Draw(c).rounded_rectangle([x0 + 24, yy + 24, x0 + 24 + lw, yy + 24 + 56], 28, fill=(255, 255, 255, 235) if i < 2 else (18, 18, 20, 235))
        text(c, labels[i], (x0 + 24 + lw / 2, yy + 52), f, INK + (255,) if i < 2 else (255, 255, 255, 255), "mm")
    pill(c, f'{s["r"]}/10', x0 + tw - 90, y0 + 2 * (th + gap) + 52, (18, 18, 20, 235), (255, 255, 255), F("b", 30))
    logo(c, W / 2, H - 80, 260, dark=True)
    save(c, f"{n}_5")


if __name__ == "__main__":
    import sys
    for n in (sys.argv[1:] or list(SH)):
        for d in (d_split, d_number, d_card, d_spot, d_strip):
            d(n, SH[n])

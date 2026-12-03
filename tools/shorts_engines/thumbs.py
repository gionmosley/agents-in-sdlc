"""Instant Regrets Shorts/Reels covers (1080x1920), two looks per Short, composited from the real footage.

A "the moment": impact frame full-bleed, 2-line Anton headline (white + lime), red ring + arrow on the cause,
             Paper Bag reaction cutout bottom-right with a white sticker outline.
B "before / after": split screen, BEFORE / AFTER chips, verdict pill on the divider, Paper Bag holding his
             scorecard with the score drawn on it.
Key content stays inside y 240-1680 so the Reels 3:4 grid crop keeps it.
Usage: python3 thumbs.py OUTDIR [name ...]"""
import io, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); SC = os.path.dirname(HERE)
LIB = "/home/user/agents-in-sdlc/deliverables/reaction_library"
W, H = 1080, 1920
ANTON = f"{HERE}/fonts/Anton-Regular.ttf"
WHITE, LIME, RED, INK, CREAM = (255, 255, 255), (196, 248, 42), (232, 44, 52), (14, 14, 16), (242, 236, 222)

# name: clip, A (t, focus fx fy, zoom, headline lines, ring fx fy r, reaction), B (before t/focus, after t/focus, verdict, score)
SHORTS = {
    "carolina_reaper": dict(clip="U1", A=(20.5, (0.5, 0.5), 1.0, ["WORST SNACK", "EVER"], (0.2, 0.3, 0.1), "facepalm"),
                            B=((2.6, (0.6, 0.3)), (20.5, (0.5, 0.3)), "PEPPER WINS", 8), square=True, sideA="R", hA=760, hB=820),
    "lake_belly_flop": dict(clip="U2", A=(7.5, (0.42, 0.42), 1.0, ["10 FOR EFFORT", "0 FOR FORM"], (0.39, 0.56, 0.1), "popcorn"),
                            B=((6.9, (0.5, 0.35)), (7.9, (0.42, 0.45)), "WATER WINS", 5)),
    "quad_wheelie": dict(clip="U3", A=(4.8, (0.5, 0.5), 1.0, ["WHEELIE", "TOO FAR"], (0.42, 0.6, 0.14), "mind"),
                         B=((1.0, (0.4, 0.5)), (3.7, (0.35, 0.45)), "ROAD WINS", 7)),
    "queue_rope": dict(clip="U4", A=(2.75, (0.65, 0.55), 1.0, ["HE TRIED TO", "HURDLE IT"], (0.74, 0.62, 0.12), "facepalm"), sideA="L",
                       B=((2.3, (0.55, 0.45)), (3.6, (0.5, 0.55)), "ROPE WINS", 7)),
    "firework": dict(clip="U5", A=(7.0, (0.6, 0.5), 1.0, ["NEVER", "GO BACK"], (0.45, 0.55, 0.12), "mind"), sideA="R", hA=780,
                     B=((2.0, (0.3, 0.5)), (7.0, (0.45, 0.55)), "FIREWORK WINS", 8)),
    "patio_parkour": dict(clip="V1", A=(2.05, (0.4, 0.55), 1.0, ["WRONG", "TABLE"], (0.44, 0.79, 0.12), "shrug"), sideA="L", hA=700,
                          B=((1.8, (0.42, 0.4)), (2.6, (0.4, 0.5)), "TABLE WINS", 6)),
    "scooter_drop_in": dict(clip="V2", A=(1.9, (0.4, 0.5), 1.0, ["HELMET", "MVP"], (0.74, 0.6, 0.08), "popcorn"), hA=760,
                            B=((0.9, (0.4, 0.45)), (2.0, (0.55, 0.5)), "RAMP WINS", 5)),
}
REACT = {"facepalm": ("react_03_facepalm.mp4", 2.0), "popcorn": ("react_09_popcorn_wait_for_it.mp4", 1.0),
         "mind": ("react_11_mind_blown.mp4", 1.2), "shrug": ("react_08_shrug_thumbs_down.mp4", 2.2),
         "score": ("react_10_judge_scorecard.mp4", 110 / 30)}


def grab(path, t, vf=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1"] + (["-vf", vf] if vf else []) + \
          ["-f", "image2pipe", "-vcodec", "png", "-"]
    return Image.open(io.BytesIO(subprocess.run(cmd, capture_output=True, check=True).stdout)).convert("RGB")


def cover(im, w, h, focus=(0.5, 0.5), zoom=1.0):
    s = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int(np.clip(focus[0] * im.width - w / 2, 0, im.width - w)); y = int(np.clip(focus[1] * im.height - h / 2, 0, im.height - h))
    return im.crop((x, y, x + w, y + h)), (s, x, y)


def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.12); im = ImageEnhance.Color(im).enhance(1.18)
    return im.filter(ImageFilter.UnsharpMask(2, 80, 2))


def vignette(im, k=0.5):
    yy, xx = np.mgrid[0:im.height, 0:im.width].astype(np.float32)
    r = np.sqrt(((xx - im.width / 2) / (im.width / 1.3)) ** 2 + ((yy - im.height / 2) / (im.height / 1.3)) ** 2)
    a = np.asarray(im, np.float32) * np.clip(1 - k * r ** 2, 0.35, 1)[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


_CUT = {}


def cutout(kind, score=None):
    key = (kind, score)
    if key in _CUT: return _CUT[key]
    f, t = REACT[kind]
    fr = grab(f"{LIB}/{f}", t, "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920")
    if score is not None:
        sys.path.insert(0, HERE); import kit
        fr = Image.fromarray(kit.put_score(np.asarray(fr), 110, score))
    from rembg import new_session, remove
    small = fr.resize((540, 960))
    m = np.maximum(*[np.asarray(remove(small, session=new_session(n), only_mask=True), np.float32) for n in ("u2net_human_seg", "u2net")])
    m = Image.fromarray(np.clip((m - 60) * 2, 0, 255).astype(np.uint8)).resize((1080, 1920), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
    rgba = fr.convert("RGBA"); rgba.putalpha(m)
    rgba = rgba.crop(m.point(lambda v: 255 if v > 40 else 0).getbbox())
    _CUT[key] = rgba
    return rgba


def sticker(cut, height, outline=14):
    s = height / cut.height; c = cut.resize((int(cut.width * s), height), Image.LANCZOS)
    pad = outline * 3; base = Image.new("RGBA", (c.width + 2 * pad, c.height + 2 * pad), (0, 0, 0, 0))
    a = Image.new("L", base.size, 0); a.paste(c.split()[3], (pad, pad))
    ring = a.point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(outline * 2 + 1)).filter(ImageFilter.GaussianBlur(1))
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); sh.putalpha(ring.point(lambda v: int(v * 0.55)))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (10, 18))
    wl = Image.new("RGBA", base.size, WHITE + (255,)); wl.putalpha(ring); base.alpha_composite(wl)
    base.alpha_composite(c, (pad, pad))
    return base


def font(size): return ImageFont.truetype(ANTON, size)


def text_line(s, size, fill, stroke=12):
    f = font(size); w = int(f.getlength(s)) + 4 * stroke; h = int(size * 1.35) + 4 * stroke
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((2 * stroke, stroke), s, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=INK + (255,))
    im = im.crop(im.getbbox())
    sh = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (20, 28), im)
    out = sh.filter(ImageFilter.GaussianBlur(10)); out.alpha_composite(im, (20, 20))
    return out


def headline(base, lines, top=270, maxw=980):
    y = top
    for i, (s, col) in enumerate(zip(lines, [WHITE, LIME])):
        size = 190 if i == 0 else 210
        im = text_line(s, size, col)
        if im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
        base.alpha_composite(im, (int(W / 2 - im.width / 2), y)); y += im.height - 30
    return y


def ring_arrow(base, cx, cy, r, from_xy):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for col, wdt in ((WHITE, 26), (RED, 14)):
        d.ellipse([cx - r, cy - r * 0.9, cx + r, cy + r * 0.9], outline=col + (255,), width=wdt)
    fx, fy = from_xy; v = np.array([cx - fx, cy - fy], float); L = np.linalg.norm(v)
    if L > r * 1.6:
        u = v / L; tip = np.array([cx, cy]) - u * (r + 18); tail = np.array([fx, fy]) + u * 10
        nrm = np.array([-u[1], u[0]])
        for col, wdt, hs in ((WHITE, 30, 62), (RED, 16, 50)):
            d.line([tuple(tail), tuple(tip - u * hs * 0.6)], fill=col + (255,), width=wdt)
            d.polygon([tuple(tip), tuple(tip - u * hs + nrm * hs * 0.6), tuple(tip - u * hs - nrm * hs * 0.6)], fill=col + (255,))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(lay.split()[3].point(lambda v: int(v * 0.5)))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); base.alpha_composite(lay)


def chip(base, x, y, s, bg, fg, size=58):
    f = font(size); w = int(f.getlength(s)) + 56; h = int(size * 1.45)
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bg + (255,)); d.text((w / 2, h / 2), s, font=f, fill=fg + (255,), anchor="mm")
    base.alpha_composite(c, (int(x), int(y)))
    return w, h


def logo(base, y=150):
    sys.path.insert(0, HERE)
    from fx import logo as L
    out = L(base.convert("RGB"), "word", 300, (540, y), color="white")
    base.paste(out.convert("RGBA"))


def make_A(name, cfg):
    t, focus, zoom, lines, (rx, ry, rr), react = cfg["A"]
    src = grab(f"{SC}/uploads/clip{cfg['clip']}.mp4", t)
    if cfg.get("square"):       # whole square on a blurred, darkened copy of itself
        bgb, _ = cover(src, W, H); bgb = ImageEnhance.Brightness(bgb.filter(ImageFilter.GaussianBlur(40))).enhance(0.55)
        s = W / src.width; x0, y0 = 0, -620; bgb.paste(grade(src.resize((W, int(src.height * s)), Image.LANCZOS)), (0, 620))
        base = vignette(bgb, 0.35).convert("RGBA")
    else:
        bg, (s, x0, y0) = cover(src, W, H, focus, zoom)
        base = vignette(grade(bg), 0.45).convert("RGBA")
    grad = Image.new("L", (1, H)); grad.putdata([int(200 * max(0, 1 - y / 820)) for y in range(H)])
    top = Image.new("RGBA", (W, H), (0, 0, 0, 255)); top.putalpha(grad.resize((W, H))); base.alpha_composite(top)
    cx, cy = rx * src.width * s - x0, ry * src.height * s - y0; r = rr * W * 1.2
    bottom = headline(base, lines)
    ring_arrow(base, cx, cy, r, (W * 0.5, bottom + 10) if cy > bottom + r * 2 else (cx, cy))
    st = sticker(cutout(react), cfg.get("hA", 900))
    side = cfg.get("sideA") or ("L" if cx > W * 0.55 else "R")
    base.alpha_composite(st, ((-70) if side == "L" else (W - st.width + 70), H - st.height + 40))
    logo(base)
    return base.convert("RGB")


def make_B(name, cfg):
    (tb, fb), (ta, fa), verdict, score = cfg["B"]
    clip = f"{SC}/uploads/clip{cfg['clip']}.mp4"
    top, _ = cover(grab(clip, tb), W, H // 2, fb); bot, _ = cover(grab(clip, ta), W, H // 2, fa)
    base = Image.new("RGBA", (W, H)); base.paste(vignette(grade(top), 0.35), (0, 0)); base.paste(vignette(grade(bot), 0.35), (0, H // 2))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(shade)
    d.rectangle([0, 0, W, 420], fill=(0, 0, 0, 110)); base.alpha_composite(shade.filter(ImageFilter.GaussianBlur(60)))
    ImageDraw.Draw(base).rectangle([0, H // 2 - 9, W, H // 2 + 9], fill=LIME + (255,))
    chip(base, 50, 270, "BEFORE", WHITE, INK); chip(base, 50, H // 2 + 95, "AFTER", RED, WHITE)
    vw, vh = chip(base, 0, -500, verdict, INK, LIME, 70)              # measure
    chip(base, 50, H // 2 - vh // 2, verdict, INK, LIME, 70)
    st = sticker(cutout("score", score), cfg.get("hB", 980))
    base.alpha_composite(st, (W - st.width + 90, H - st.height + 60))
    logo(base)
    return base.convert("RGB")


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    names = sys.argv[2:] or list(SHORTS)
    for n in names:
        make_A(n, SHORTS[n]).save(f"{out}/{n}_A.jpg", quality=92)
        make_B(n, SHORTS[n]).save(f"{out}/{n}_B.jpg", quality=92)
        print("ok", n)

"""Frame-level motion-graphics helpers (PIL + numpy)."""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
FPS = 30
ANTON = os.path.join(HERE, "fonts/Anton-Regular.ttf")
BEBAS = os.path.join(HERE, "fonts/BebasNeue-Regular.ttf")
RED = (235, 28, 36)
YEL = (255, 214, 0)
_fonts = {}
rng = np.random.default_rng(3)


def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]


def load_frames(path, w=1280, h=720, fps=FPS):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}:flags=lanczos",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw, np.uint8)[: n * w * h * 3].reshape(n, h, w, 3)


def up(arr):
    """720p numpy -> 1080p PIL with mild sharpen"""
    im = Image.fromarray(arr).resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))


def zoom(im, s, cx=0.5, cy=0.5, dx=0, dy=0):
    if s == 1 and dx == 0 and dy == 0:
        return im
    cw, ch = W / s, H / s
    x0 = min(max(cx * W - cw / 2 + dx, 0), W - cw)
    y0 = min(max(cy * H - ch / 2 + dy, 0), H - ch)
    return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)


def rgb_split(im, px):
    px = int(px)
    if px <= 0:
        return im
    a = np.asarray(im)
    out = a.copy()
    px = int(px)
    out[:, px:, 0] = a[:, :-px, 0]
    out[:, :-px, 2] = a[:, px:, 2]
    return Image.fromarray(out)


def slice_glitch(im, amount, seed):
    r = np.random.default_rng(seed)
    a = np.asarray(im).copy()
    for _ in range(int(6 * amount) + 2):
        y = r.integers(0, H - 20)
        h = r.integers(8, 90)
        sh = int(r.integers(-160, 160) * amount)
        a[y : y + h] = np.roll(a[y : y + h], sh, axis=1)
    return Image.fromarray(a)


def flash(im, a, color=(255, 255, 255)):
    if a <= 0:
        return im
    return Image.blend(im, Image.new("RGB", (W, H), color), min(a, 1))


def grade(im, contrast=1.12, sat=1.15, bright=1.0):
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(sat)
    if bright != 1:
        im = ImageEnhance.Brightness(im).enhance(bright)
    return im


_vig = None


def vignette(im, strength=0.45):
    global _vig
    if _vig is None:
        y, x = np.ogrid[:H, :W]
        d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _vig = np.clip(1 - strength * (d / 1.414) ** 2.2, 0, 1)[..., None]
    return Image.fromarray((np.asarray(im) * _vig).astype(np.uint8))


def grain(im, amt=7, seed=0):
    r = np.random.default_rng(seed)
    n = r.normal(0, amt, (H // 2, W // 2, 1))
    n = np.repeat(np.repeat(n, 2, 0), 2, 1)
    return Image.fromarray(np.clip(np.asarray(im).astype(np.int16) + n, 0, 255).astype(np.uint8))


def bars(im, frac):
    """cinematic 2.39 letterbox, frac 0..1"""
    if frac <= 0:
        return im
    bh = int(((H - W / 2.39) / 2) * frac)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, bh], fill=(0, 0, 0))
    d.rectangle([0, H - bh, W, H], fill=(0, 0, 0))
    return im


def text(im, s, size, xy=("c", "c"), fill=(255, 255, 255), fnt=ANTON, stroke=0, stroke_fill=(0, 0, 0),
         scale=1.0, alpha=1.0, rot=0, tracking=0, shadow=True, dx=0, dy=0):
    """draw text centered (or anchored) with scale/alpha/rotation via a layer"""
    if alpha <= 0 or scale <= 0:
        return im
    f = font(fnt, max(4, int(size)))
    # measure with tracking
    chars = list(s)
    widths = [f.getbbox(c)[2] - f.getbbox(c)[0] if c != " " else size * 0.28 for c in chars]
    tw = int(sum(widths) + tracking * (len(chars) - 1)) + stroke * 2 + 40
    asc, desc = f.getmetrics()
    th = asc + desc + stroke * 2 + 40
    layer = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x = 20 + stroke
    for c, w_ in zip(chars, widths):
        if shadow:
            d.text((x + 6, 20 + stroke + 8), c, font=f, fill=(0, 0, 0, 150))
        d.text((x, 20 + stroke), c, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=stroke_fill)
        x += w_ + tracking
    if scale != 1:
        layer = layer.resize((max(1, int(tw * scale)), max(1, int(th * scale))), Image.BICUBIC)
    if rot:
        layer = layer.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        a = layer.split()[3].point(lambda v: int(v * alpha))
        layer.putalpha(a)
    lw, lh = layer.size
    px = {"c": W / 2 - lw / 2, "l": 80, "r": W - 80 - lw}.get(xy[0], xy[0]) if isinstance(xy[0], str) else xy[0] - lw / 2
    py = {"c": H / 2 - lh / 2, "t": 60, "b": H - 60 - lh}.get(xy[1], xy[1]) if isinstance(xy[1], str) else xy[1] - lh / 2
    im = im.convert("RGBA")
    im.alpha_composite(layer, (int(px + dx), int(py + dy)))
    return im.convert("RGB")


def box(im, x0, y0, x1, y1, fill, alpha=1.0):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle([x0, y0, x1, y1], fill=fill + (int(255 * alpha),))
    im = im.convert("RGBA")
    im.alpha_composite(ov)
    return im.convert("RGB")


def ease_out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = min(max(x, 0), 1)
    return x ** 3


def overshoot(x):
    x = min(max(x, 0), 1)
    c1, c3 = 1.9, 2.9
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


POPX = os.path.join(HERE, "fonts/Poppins-ExtraBold.ttf")
POPB = os.path.join(HERE, "fonts/Poppins-Bold.ttf")
POPM = os.path.join(HERE, "fonts/Poppins-Medium.ttf")
_logos = {}


def logo(im, name, width, center=(W / 2, H / 2), alpha=1.0, color="black", rot=0):
    """paste brand logo (alpha-sharpened when upscaled)"""
    if alpha <= 0 or width < 4:
        return im
    k = (name, color, int(width))
    if k not in _logos:
        src = Image.open(os.path.join(HERE, f"logo_{name}_{color}.png"))
        h = int(src.height * width / src.width)
        lg = src.resize((int(width), max(1, h)), Image.LANCZOS)
        a = np.asarray(lg.split()[3]).astype(np.float32) / 255
        a = np.clip((a - 0.5) * 2.2 + 0.5, 0, 1)  # crisp edges after upscale
        lg.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
        _logos[k] = lg
    lg = _logos[k]
    if rot:
        lg = lg.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        lg = lg.copy()
        lg.putalpha(lg.split()[3].point(lambda v: int(v * alpha)))
    im = im.convert("RGBA")
    im.alpha_composite(lg, (int(center[0] - lg.width / 2), int(center[1] - lg.height / 2)))
    return im.convert("RGB")

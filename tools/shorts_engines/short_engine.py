"""Instant Regrets Shorts engine — the v5 layout as a reusable template.

Beats: impact flash-forward hook -> rewind scrub -> BEFORE (watch-this + VO1) -> fail realtime ->
speed-ramp slow-mo with bars (VO2 lands on impact) -> impact frames + shockwave -> FLINCH ->
FACEPALM (VO3) -> SLOW CLAP + gauge (VO4) -> loop dive back to frame 1.
No text, no stickers, no REC/viewfinder graphics.
"""
import math, subprocess, sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
import sfx
from fx import ease_in, ease_out
from short_v4 import (radial_blur, whip, shockwave, impact_frame, bloom, light_leak, grain, scrub_bar, gauge, vignette)
from short_v3 import zoom, rgb, flash, rewind_tape, slide_whistle
import regret_meter
import captions as CAP

SW, SH, FPS = 1080, 1920, 30
RED = (235, 28, 36)
LIB = "/home/user/agents-in-sdlc/deliverables/reaction_library"


def load_clip(path, t0=0.0, dur=None, fit="cover", fg_y=0.46, crop_x=0.5):
    """any source -> 1080x1920 frames. cover = scale+crop; blur = full frame over a blurred zoomed copy"""
    vf = f"fps={FPS},scale={SW}:{SH}:force_original_aspect_ratio=increase:flags=lanczos,crop={SW}:{SH}:(iw-{SW})*{crop_x}:0,unsharp=5:5:0.6"
    if fit == "blur":
        vf = (f"fps={FPS},split[a][b];[a]scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH},"
              f"gblur=sigma=40,eq=brightness=-0.12:saturation=1.1[bg];[b]scale={SW}:-2:flags=lanczos,unsharp=5:5:0.6[fg];"
              f"[bg][fg]overlay=0:(H-h)*{fg_y}")
    cmd = ["ffmpeg", "-v", "error", "-ss", str(t0)] + (["-t", str(dur)] if dur else []) + ["-i", path, "-vf", vf,
                                                                                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (SW * SH * 3)
    return np.frombuffer(raw, np.uint8)[: n * SW * SH * 3].reshape(n, SH, SW, 3)


def pcm(path, ss=None, dur=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-t", str(dur)] if dur else []) + \
          ["-i", path, "-f", "s16le", "-ac", "2", "-ar", str(sfx.SR), "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.int16)
    return a[: len(a) // 2 * 2].reshape(-1, 2).astype(np.float32) / 32768


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout)


class Short:
    def __init__(self, cfg):
        self.c = c = cfg
        self.Fsrc = load_clip(c["clip"], fit=c.get("fit", "cover"), crop_x=c.get("crop_x", 0.5))
        # reaction slots (swappable per Short)
        RX = {"watch": ("react_01_watch_this.mp4", 0.5), "cant_watch": ("react_05_cant_watch.mp4", 0.5)}
        HX = {"flinch": ("react_02_flinch.mp4", 0.75, 0.86, 0.75), "cant_watch": ("react_05_cant_watch.mp4", 0.45, 0.72, 1.15),
              "double_take": ("react_07_double_take.mp4", 1.15, 1.5, 1.3)}
        AX = {"facepalm": ("react_03_facepalm.mp4", 0.9, 3.1), "laughing": ("react_06_laughing.mp4", 0.5, 3.2),
              "double_take": ("react_07_double_take.mp4", 0.6, 3.0)}
        VX = {"clap": ("react_04_slow_clap.mp4", 1.0, (1.32, 2.10, 2.84, 3.58), 4.6),
              "shrug": ("react_08_shrug_thumbs_down.mp4", 0.5, (1.0, 1.35, 1.7, 2.05), 3.55)}
        self.aft_file, self.aft_ss, self.aft_max = AX[c.get("after_react", "facepalm")]
        self.ver_file, self.ver_ss, self.ver_hits, self.ver_max = VX[c.get("verdict", "clap")]
        self.bef_file, self.bef_ss = RX[c.get("before", "watch")]
        self.hit_file, self.hit_ss, self.hit_t, self.hit_len = HX[c.get("impact_react", "flinch")]
        vo = c["vo"]
        self.vod = [dur(v) for v in vo]
        # ---- timeline ----
        self.A1, self.B1 = 0.45, 0.85
        self.BEF = max(self.vod[0] + 0.35, 2.4)                       # before shot length
        self.C1 = self.B1 + self.BEF
        self.D_RT1 = c["sl0"] - c["run0"]
        slow_len = self.vod[1] + 0.05                                  # VO2 ends on impact
        self.SLOW = float(np.clip((c["imp"] - c["sl0"]) / slow_len, 0.12, 0.6))
        self.IMPACT_T = self.C1 + self.D_RT1 + (c["imp"] - c["sl0"]) / self.SLOW
        self.SPL1 = self.IMPACT_T + c.get("after", 0.6)
        self.FL1 = self.SPL1 + self.hit_len
        # segments always fit their voiceover line; past the clip's end the reaction holds its last (neutral) frame
        self.FP1 = self.FL1 + max(self.vod[2] + 0.45, 2.0)
        self.CL1 = self.FP1 + max(self.vod[3] + 0.6, (self.ver_hits[3] - self.ver_ss) + 1.0)
        self.TOTAL = self.CL1 + 0.35
        self.R = {"watch": load_clip(f"{LIB}/{self.bef_file}", self.bef_ss, self.BEF + 0.2),
                  "flinch": load_clip(f"{LIB}/{self.hit_file}", self.hit_ss, self.hit_len + 0.2),
                  "facepalm": load_clip(f"{LIB}/{self.aft_file}", self.aft_ss, self.FP1 - self.FL1 + 0.2),
                  "clap": load_clip(f"{LIB}/{self.ver_file}", self.ver_ss, self.CL1 - self.FP1 + 0.2)}
        self.CLAPS = [self.FP1 + (x - self.ver_ss) for x in self.ver_hits]
        self.SPLASH = (c["fx_center"][0] * SW, c["fx_center"][1] * SH)
        self.cap = None
        if c.get("captions"):
            starts = [self.B1 + 0.1, self.C1 - 0.05, self.FL1 + 0.15, self.FP1 + 0.2]
            self.cap = CAP.Captions(list(zip(c["vo"], c["vo_text"], starts)))
        print(f"{c['name']}: total {self.TOTAL:.2f}s, impact {self.IMPACT_T:.2f}s, slow {self.SLOW:.2f}x")

    # ---- sources ----
    def fail(self, src):
        a = self.Fsrc; f = src * FPS; i = int(np.clip(f, 0, len(a) - 1)); j = min(i + 1, len(a) - 1); w = f - int(f)
        if w < 0.02:
            return Image.fromarray(a[i])
        return Image.fromarray((a[i].astype(np.float32) * (1 - w) + a[j].astype(np.float32) * w).astype(np.uint8))

    def react(self, name, lt):
        a = self.R[name]; return Image.fromarray(a[min(int(lt * FPS), len(a) - 1)])

    def look(self, im, t, lt, leak=(255, 140, 60)):
        if lt < 0.14:
            im = whip(im, 300 * (1 - lt / 0.14))
        return vignette(light_leak(im, t, 0.18, leak), 0.3)

    # ---- picture ----
    def frame(self, t):
        im = self._frame(t)
        return self.cap.draw(im, t) if self.cap else im

    def _frame(self, t):
        c = self.c
        if t < self.A1:  # hook: impact frames + shockwave on the impact peak
            base = self.fail(c["peak"])
            p = t / self.A1
            im = zoom(base, 1.2 - 0.14 * ease_out(p), *self.SPLASH, dx=22 * (1 - p) * math.sin(t * 90), dy=16 * (1 - p) * math.cos(t * 70))
            im = radial_blur(im, 0.03 * (1 - p), *self.SPLASH)
            im = shockwave(im, *self.SPLASH, r=200 + 1400 * ease_out(p))
            return vignette(rgb(bloom(im, 0.45 * (1 - p)), 10 * (1 - p)))
        if t < self.B1:  # rewind with trails + scrub bar
            p = (t - self.A1) / (self.B1 - self.A1)
            src = c["peak"] - (c["peak"] - c["run0"]) * ease_in(p)
            acc = sum(np.asarray(self.fail(src + 0.06 * k), np.float32) for k in range(4)) / 4
            im = rgb(ImageEnhance.Color(Image.fromarray(acc.astype(np.uint8))).enhance(0.55), 8)
            return scrub_bar(vignette(im), 0.9 - 0.75 * ease_in(p))
        if t < self.C1:  # BEFORE: watch this
            lt = t - self.B1
            im = self.look(self.react("watch", lt), t, lt)
            zt = t - (self.C1 - 0.25)
            if zt > 0:
                q = ease_in(zt / 0.25)
                im = radial_blur(zoom(im, 1 + 3 * q, SW / 2, SH * 0.32), 0.3 * q, SW / 2, SH * 0.32)
                im = flash(im, max(0, (q - 0.5) / 0.5))
            return grain(im, t)
        if t < self.SPL1:  # THE FAIL
            lt = t - self.C1
            if t < self.IMPACT_T:
                slow = lt >= self.D_RT1
                src = c["run0"] + lt if not slow else c["sl0"] + (lt - self.D_RT1) * self.SLOW
                im = self.fail(src)
                if lt < 0.15:
                    im = flash(radial_blur(im, 0.15 * (1 - lt / 0.15)), 1 - lt / 0.15)
                if slow:
                    k = min(1, (lt - self.D_RT1) / 0.3)
                    im = ImageEnhance.Color(im).enhance(1 - 0.35 * k)
                    d = ImageDraw.Draw(im); bh = int(150 * ease_out(k))
                    d.rectangle([0, 0, SW, bh], fill=(0, 0, 0)); d.rectangle([0, SH - bh, SW, SH], fill=(0, 0, 0))
                return grain(vignette(im, 0.35), t)
            di = t - self.IMPACT_T
            im = self.fail(c["imp"] + di)
            if di < 2 / FPS:
                return impact_frame(im, int(di * FPS))
            k = max(0.0, 1 - di / min(0.6, self.SPL1 - self.IMPACT_T))
            im = zoom(im, 1 + 0.16 * k, *self.SPLASH, dx=30 * k * math.sin(di * 95), dy=24 * k * math.cos(di * 80))
            im = shockwave(im, *self.SPLASH, r=150 + 1500 * ease_out(di / 0.55))
            im = rgb(bloom(im, 0.9 * k), 18 * k)
            if self.SPL1 - t < 0.1:
                im = whip(im, 300 * (1 - (self.SPL1 - t) / 0.1))
            return grain(vignette(im, 0.35), t)
        if t < self.FL1:  # FLINCH
            lt = t - self.SPL1
            im = self.react("flinch", lt)
            rec = (self.hit_ss + lt) - self.hit_t
            if 0 <= rec < 0.3:
                kk = 1 - rec / 0.3
                im = rgb(zoom(im, 1 + 0.1 * kk, dx=20 * kk * math.sin(rec * 90)), 14 * kk)
            return grain(self.look(im, t, lt, (255, 90, 70)), t)
        if t < self.FP1:  # FACEPALM
            lt = t - self.FL1
            return grain(self.look(self.react("facepalm", lt), t, lt), t)
        if t < self.CL1:  # SLOW CLAP + gauge
            lt = t - self.FP1
            im = self.react("clap", lt)
            hit = [x for x in self.CLAPS if t >= x]
            if hit and t - hit[-1] < 0.12:
                im = zoom(im, 1 + 0.04 * (1 - (t - hit[-1]) / 0.12))
            im = self.look(im, t, lt, (255, 90, 70))
            fill = (t - self.FP1 - 0.25) / (self.CLAPS[3] - self.FP1 - 0.25)
            slam = t - self.CLAPS[3] if t >= self.CLAPS[3] else None
            im = regret_meter.draw(im, c["rating"], c["tier"], fill, t, slam)
            return grain(im, t)
        p = (t - self.CL1) / (self.TOTAL - self.CL1)
        return flash(radial_blur(self.fail(c["peak"]), 0.3 * (1 - p), *self.SPLASH), 1 - p)

    # ---- sound ----
    def audio(self, path):
        c = self.c; SR = sfx.SR
        fxb = sfx.Mix(self.TOTAL); vob = sfx.Mix(self.TOTAL)
        fa = pcm(c["clip"]) * c.get("clip_gain", 1.0)   # turn down clips whose own audio has chatter
        seg = lambda a, b: fa[int(a * SR): int(b * SR)]
        fxb.add(seg(c["peak"], c["peak"] + self.A1), 0, 1.0); fxb.add(sfx.boom(1.0)[: int(0.6 * SR)], 0, 0.8); fxb.add(sfx.kick(), 0, 0.7)
        fxb.add(rewind_tape(self.B1 - self.A1), self.A1, 0.5); fxb.add(sfx.whoosh(0.3), self.B1 - 0.15, 0.5)
        fxb.add(pcm(f"{LIB}/{self.bef_file}", self.bef_ss, self.BEF), self.B1, 1.2)
        fxb.add(sfx.riser(0.3), self.C1 - 0.3, 0.4)
        fxb.add(seg(c["run0"], c["sl0"]), self.C1, 0.9)
        s = seg(c["sl0"], c["imp"]); n = int((self.IMPACT_T - (self.C1 + self.D_RT1)) * SR)
        fxb.add(s[np.minimum((np.arange(n) * self.SLOW).astype(int), len(s) - 1)], self.C1 + self.D_RT1, 0.6)
        fxb.add(slide_whistle(self.IMPACT_T - (self.C1 + self.D_RT1) - 0.05), self.C1 + self.D_RT1, 0.18)
        fxb.add(seg(c["imp"], c["imp"] + self.SPL1 - self.IMPACT_T), self.IMPACT_T, 1.0)
        fxb.add(sfx.boom(1.8), self.IMPACT_T, 1.0); fxb.add(sfx.kick(0.5, 120, 38), self.IMPACT_T, 0.9)
        for a, b, name, ss in [(self.SPL1, self.FL1, self.hit_file[:-4], self.hit_ss), (self.FL1, self.FP1, self.aft_file[:-4], self.aft_ss),
                               (self.FP1, self.CL1, self.ver_file[:-4], self.ver_ss)]:
            fxb.add(sfx.whoosh(0.25), a - 0.12, 0.45)
            fxb.add(pcm(f"{LIB}/{name}.mp4", ss, b - a), a, 1.4 if "clap" in name else 1.2)
        fxb.add(sfx.braam(1.5, 49), self.CLAPS[3], 0.6); fxb.add(sfx.kick(), self.CLAPS[3], 0.7); fxb.add(sfx.glitch(0.25), self.CL1, 0.4)
        t0 = self.FP1 + 0.25; span = self.CLAPS[3] - t0
        for k in range(1, c["rating"] + 1):
            fxb.add(sfx.tick(), t0 + span * k / c["rating"], 0.35)
        for v, at in zip(c["vo"], [self.B1 + 0.1, self.C1 - 0.05, self.FL1 + 0.15, self.FP1 + 0.2]):
            vob.add(pcm(v), at, 1.0)
        N = int(self.TOTAL * SR); fx_ = fxb.buf[:N]; vo = vob.buf[:N]
        fx_ = fx_ / (np.abs(fx_).max() + 1e-9)
        env = np.convolve(np.abs(vo).max(1), np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
        duck = 1 - 0.55 * np.clip(env / (env.max() + 1e-9) * 4, 0, 1)
        mix = fx_ * 0.75 * duck[:, None] + vo / (np.abs(vo).max() + 1e-9) * 0.95
        mix = np.tanh(mix * 1.2) / np.tanh(1.2)
        open(path, "wb").write((mix * 32767 * 0.92).astype(np.int16).tobytes())

    def render(self, out):
        raw = out + ".raw"; self.audio(raw)
        n = int(self.TOTAL * FPS)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}", "-r", str(FPS),
                              "-i", "-", "-f", "s16le", "-ar", str(sfx.SR), "-ac", "2", "-i", raw,
                              "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "12M", "-bufsize", "24M",
                              "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out],
                             stdin=subprocess.PIPE)
        for fi in range(n):
            p.stdin.write(self.frame(fi / FPS).tobytes())
        p.stdin.close(); p.wait(); os.remove(raw)

    def preview(self, ts, out):
        ims = [self.frame(x).resize((270, 480)) for x in ts]
        s = Image.new("RGB", (280 * len(ims), 480), "gray")
        for i, x in enumerate(ims): s.paste(x, (i * 280, 0))
        s.save(out)


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    sh = Short(cfg)
    if len(sys.argv) > 2 and sys.argv[2] == "--preview":
        sh.preview([float(x) for x in sys.argv[3:]], cfg["name"] + "_prev.jpg")
    else:
        sh.render(cfg["out"]); print("done", cfg["out"])

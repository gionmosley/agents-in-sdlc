"""Original synthesized trailer sound design (numpy only). 48 kHz stereo float."""
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(d * SR)) / SR


def env_exp(d, k):
    return np.exp(-t(d) * k)


def lp(x, a):
    """one-pole lowpass, a in (0,1): higher = brighter"""
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc)
        y[i] = acc
    return y


def lp_fast(x, a, passes=1):
    # vectorised-ish IIR via cumulative trick is unstable; use FFT lowpass instead
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    fc = a
    X *= 1 / (1 + (f / fc) ** (2 * passes))
    return np.fft.irfft(X, len(x))


def hp_fast(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (fc / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))


def kick(d=0.45, f0=150, f1=42):
    tt = t(d)
    f = f1 + (f0 - f1) * np.exp(-tt * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * env_exp(d, 7)
    click = rng.standard_normal(len(tt)) * np.exp(-tt * 300) * 0.3
    return np.tanh((x + click) * 1.6)


def snare(d=0.3):
    tt = t(d)
    n = hp_fast(rng.standard_normal(len(tt)), 1200) * np.exp(-tt * 18)
    b = np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 30)
    return np.tanh((n * 0.9 + b * 0.6) * 1.4)


def hat(d=0.06):
    tt = t(d)
    return hp_fast(rng.standard_normal(len(tt)), 7000) * np.exp(-tt * 70) * 0.5


def braam(d=2.2, f=55):
    """big brassy trailer hit"""
    tt = t(d)
    x = np.zeros_like(tt)
    for k, det in enumerate([0, 0.6, -0.5, 1.1]):
        ff = f * (1 + det / 100)
        saw = 2 * ((tt * ff) % 1) - 1
        x += saw
        x += 0.5 * (2 * ((tt * ff * 2) % 1) - 1)
    x = lp_fast(x, 900, 2)
    sub = np.sin(2 * np.pi * f * tt) * 1.2
    e = np.minimum(tt / 0.01, 1) * np.exp(-tt * 1.4)
    return np.tanh((x * 0.35 + sub) * e * 1.8)


def boom(d=2.5):
    tt = t(d)
    f = 30 + 70 * np.exp(-tt * 6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-tt * 1.6)
    n = lp_fast(rng.standard_normal(len(tt)), 400) * np.exp(-tt * 4) * 2
    return np.tanh((x * 1.5 + n) * 1.5)


def whoosh(d=0.5, rev=False):
    tt = t(d)
    n = rng.standard_normal(len(tt))
    # sweep band by mixing lp at two cutoffs
    lo = lp_fast(n, 600)
    hi = hp_fast(n, 2500)
    pos = tt / d
    shape = np.sin(np.pi * pos) ** 2
    x = (lo * (1 - pos) + hi * pos * 0.6) * shape
    if rev:
        x = x[::-1]
    return x / (np.abs(x).max() + 1e-9)


def riser(d=1.5):
    tt = t(d)
    n = rng.standard_normal(len(tt))
    hi = hp_fast(n, 3000)
    tone_f = 200 * (8 ** (tt / d))
    tone = np.sin(2 * np.pi * np.cumsum(tone_f) / SR)
    e = (tt / d) ** 2.2
    x = (hi * 0.6 + tone * 0.4) * e
    return x / (np.abs(x).max() + 1e-9)


def heartbeat():
    a = kick(0.35, 90, 38) * 0.9
    b = kick(0.35, 80, 36) * 0.6
    out = np.zeros(int(0.6 * SR))
    out[: len(a)] += a
    o = int(0.22 * SR)
    out[o : o + len(b)] += b[: len(out) - o]
    return lp_fast(out, 300)


def glitch(d=0.25):
    tt = t(d)
    sq = np.sign(np.sin(2 * np.pi * rng.choice([180, 360, 720, 1440]) * tt))
    gate = (np.floor(tt * 60) % 2)
    x = sq * gate * 0.4 + hp_fast(rng.standard_normal(len(tt)), 4000) * 0.4
    return x * np.exp(-tt * 6)


def tick():
    tt = t(0.03)
    return np.sin(2 * np.pi * 2500 * tt) * np.exp(-tt * 200) * 0.6


def tinnitus(d=1.0):
    tt = t(d)
    return np.sin(2 * np.pi * 6000 * tt) * np.minimum(tt / 0.05, 1) * np.exp(-tt * 2) * 0.12


class Mix:
    def __init__(self, dur):
        self.buf = np.zeros((int(dur * SR) + SR, 2))

    def add(self, x, at, gain=1.0, pan=0.0):
        if x.ndim == 1:
            l = x * gain * np.sqrt((1 - pan) / 2) * np.sqrt(2)
            r = x * gain * np.sqrt((1 + pan) / 2) * np.sqrt(2)
            x = np.stack([l, r], 1)
        else:
            x = x * gain
        i = int(at * SR)
        if i < 0:
            x = x[-i:]
            i = 0
        n = min(len(x), len(self.buf) - i)
        self.buf[i : i + n] += x[:n]

import os
import thumbs_v2 as V
import thumbs_v4 as T4
UP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
V.CLIPS.update({"teeth": f"{UP}/clipE.mp4", "dog": f"{UP}/clipF.mp4", "ladder": f"{UP}/clipG.mp4"})
NEW = {
    "teeth": dict(acc=(139, 92, 246), line="her teeth lost.", tier="ouch", r=4, before=0.5, during=1.45, hero=1.6, after=3.6),
    "dog": dict(acc=(13, 160, 150), line="the dog had plans.", tier="splash", r=3, before=4.3, during=5.0, hero=5.9, after=6.6),
    "ladder": dict(acc=(232, 150, 20), line="the ladder won.", tier="brutal", r=8, before=0.2, during=0.95, hero=1.05, after=3.0),
}
T4.SH.update(NEW)
CROP = {("ladder", None): (0.6, 0.28), ("dog", 4.3): (0.5, 0.78)}
_grab = V.grab
def grab(name, t, size=None, fit="cover"):
    c = CROP.get((name, t), CROP.get((name, None), (0.5, 0.5)))
    im = _grab(name, t)
    return V.cover(im, size, c) if size else im
V.grab = grab
for n, s in NEW.items():
    for d in (T4.d_split, T4.d_number, T4.d_card, T4.d_spot, T4.d_strip):
        d(n, s)

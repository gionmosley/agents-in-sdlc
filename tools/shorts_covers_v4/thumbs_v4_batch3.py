import os
import thumbs_v2 as V
import thumbs_v4 as T4
UP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
V.CLIPS.update({"atv": f"{UP}/clipH1.mp4", "piggyback": f"{UP}/clipH2.mp4", "climb": f"{UP}/clipH3.mp4",
                "prank": f"{UP}/clipH4.mp4", "doorbell": f"{UP}/clipH5.mp4"})
NEW = {
    "atv": dict(acc=(220, 38, 38), line="no landing gear.", tier="pileup", r=9, before=0.9, during=2.0, hero=2.6, after=4.5),
    "piggyback": dict(acc=(219, 39, 119), line="the knees quit.", tier="yikes", r=7, before=6.0, during=7.8, hero=7.9, after=9.5),
    "climb": dict(acc=(22, 163, 74), line="gravity said no.", tier="oof", r=6, before=2.0, during=3.15, hero=2.9, after=4.0),
    "prank": dict(acc=(79, 70, 229), line="karma was watching.", tier="karma", r=8, before=0.2, during=4.0, hero=7.6, after=8.3),
    "doorbell": dict(acc=(8, 145, 178), line="the drink didn't make it.", tier="spilled", r=7, before=0.3, during=1.1, hero=1.25, after=2.5),
}
T4.SH.update(NEW)
CROP = {("atv", None): (0.45, 0.5), ("climb", None): (0.62, 0.36), ("prank", 0.2): (0.75, 0.45), ("prank", 7.6): (0.62, 0.74), ("prank", 8.3): (0.62, 0.74)}
_grab = V.grab
def grab(name, t, size=None, fit="cover"):
    c = CROP.get((name, t), CROP.get((name, None), (0.5, 0.5)))
    im = _grab(name, t)
    return V.cover(im, size, c) if size else im
V.grab = grab
import sys
only = sys.argv[1:]
for n, s in NEW.items():
    if only and n not in only: continue
    for d in (T4.d_split, T4.d_number, T4.d_card, T4.d_spot, T4.d_strip):
        d(n, s)

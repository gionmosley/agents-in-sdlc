"""v4 covers (the Instant Regrets standard) for the 7 newest Shorts: designs 1 (duotone split), 2 (big number) and 3 (floating card)."""
import os, sys
import thumbs_v2 as V
import thumbs_v4 as T4
UP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
V.CLIPS.update({"carolina_reaper": f"{UP}/clipU1.mp4", "lake_belly_flop": f"{UP}/clipU2.mp4", "quad_wheelie": f"{UP}/clipU3.mp4",
                "queue_rope": f"{UP}/clipU4.mp4", "firework": f"{UP}/clipU5.mp4", "patio_parkour": f"{UP}/clipV1.mp4",
                "scooter_drop_in": f"{UP}/clipV2.mp4"})
NEW = {
    "carolina_reaper": dict(acc=(220, 38, 38), line="the pepper won.", tier="spicy", r=8, before=2.6, during=17.0, hero=20.5, after=34.0),
    "lake_belly_flop": dict(acc=(14, 165, 233), line="the water won.", tier="belly flop", r=5, before=6.9, during=7.5, hero=7.5, after=7.9),
    "quad_wheelie": dict(acc=(168, 85, 247), line="too much wheelie.", tier="sparks", r=7, before=1.0, during=3.7, hero=4.8, after=5.6),
    "queue_rope": dict(acc=(202, 138, 4), line="the rope won.", tier="tangled", r=7, before=2.3, during=2.75, hero=2.75, after=3.6),
    "firework": dict(acc=(249, 115, 22), line="it went off.", tier="kaboom", r=8, before=2.0, during=6.85, hero=7.0, after=7.2),
    "patio_parkour": dict(acc=(22, 163, 74), line="the table won.", tier="wobbly", r=6, before=1.8, during=2.05, hero=2.05, after=2.75),
    "scooter_drop_in": dict(acc=(37, 99, 235), line="the ramp won.", tier="faceplant", r=5, before=0.9, during=1.6, hero=1.95, after=2.2),
}
# continue the "instant regret no." series after the 13 Shorts that already have v4 covers -> 14..20
for k in ("teeth", "dog", "ladder", "atv", "piggyback", "climb", "prank", "doorbell"):
    T4.SH[k] = {}
T4.SH.update(NEW)
# crop focus per (short, time) for the hero frame (fractions of the source frame)
CROP = {("carolina_reaper", None): (0.5, 0.42), ("lake_belly_flop", None): (0.4, 0.55), ("quad_wheelie", None): (0.45, 0.55),
        ("queue_rope", None): (0.7, 0.55), ("firework", None): (0.45, 0.55), ("patio_parkour", None): (0.45, 0.6),
        ("scooter_drop_in", None): (0.55, 0.55)}
_grab = V.grab
def grab(name, t, size=None, fit="cover"):
    c = CROP.get((name, t), CROP.get((name, None), (0.5, 0.5)))
    im = _grab(name, t)
    return V.cover(im, size, c) if size else im
V.grab = grab
T4.logo = lambda *a, **k: None   # no logo on these covers (requested)
# big-number covers: a different shock gesture per Short (cut from the reaction library), not the same facepalm every time
POSE = {"carolina_reaper": ("sob", 0.78, 1040), "lake_belly_flop": ("recoil", 0.74, 1000), "quad_wheelie": ("headgrab", 0.74, 1010),
        "queue_rope": ("cantwatch", 0.74, 1020), "firework": ("explode", 0.82, 990), "patio_parkour": ("point", 0.6, 880),
        "scooter_drop_in": ("peek", 0.74, 1020)}


def d_number_pose(n, s):
    import numpy as np
    from PIL import Image
    W, H = T4.W, T4.H
    acc = s["acc"]; c = Image.new("RGBA", (W, H), acc + (255,))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(1 - np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.55) / H) ** 2) * 1.2, 0, 1)[..., None]
    a = np.asarray(c, np.float32); a[..., :3] = a[..., :3] * (0.82 + 0.25 * g); c = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    dk = tuple(int(v * 0.72) for v in acc)
    T4.text(c, str(s["r"]), (W / 2 + 10, 820), T4.F("x", 1150), dk + (255,), "mm")
    pose, scale, top = POSE[n]
    T4.place_pose(c, pose, scale, W / 2, top)
    T4.text(c, "regret level", (W / 2, 150), T4.F("b", 34), (255, 255, 255, 220), "mm", track=8)
    T4.text(c, s["tier"] + ".", (W / 2, 250), T4.wrap_fit(s["tier"] + ".", "x", 960, 140), (255, 255, 255, 255), "mm")
    T4.save(c, f"{n}_2")


only = sys.argv[1:]
for n, s in NEW.items():
    if only and n not in only: continue
    for d in (T4.d_split, d_number_pose, T4.d_card):
        d(n, s)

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
only = sys.argv[1:]
for n, s in NEW.items():
    if only and n not in only: continue
    for d in (T4.d_split, T4.d_number, T4.d_card):
        d(n, s)

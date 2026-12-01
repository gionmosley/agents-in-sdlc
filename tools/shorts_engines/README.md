# Shorts engines (the four approved styles)

These are the render scripts behind the three approved Instant Regrets styles (see `deliverables/STYLE_GUIDE.md`). They were copied
here from the working session so they survive.

| Style | Script | Depends on |
|---|---|---|
| Fail Breakdown | `short_engine.py` (+ `cfg_knicks.json` example) | `fx.py`, `sfx.py`, `short_v3.py`, `short_v4.py`, `regret_meter.py`, `captions.py` |
| Step-by-Step Tutorial | `tut_short.py` (original sign draft), `tutkit.py` (config-driven) | `kit.py`, `fx.py`, `sfx.py`, `short_v3.py`, `short_v4.py`, `regret_meter.py` |
| Dark Studio Coach | `coach_short.py` | `kit.py`, `fx.py`, `sfx.py`, `short_v3.py`, `short_v4.py`, `regret_meter.py` |
| Kinetic Type | `kinetic_nocards.py` | `fx.py`, `sfx.py`, `short_v3.py`, `short_v4.py`, `regret_meter.py`, fonts (Anton) |

## Requirements
- Python 3 with `numpy`, `Pillow`, `scipy` and `ffmpeg` on the PATH.
- `rembg` (for person mattes) and `faster-whisper` (for voiceover QA).

## Paths and assets
- **Paths:** the scripts still point at the original session layout: clips in `../uploads/`, mattes and VO word timings in `../sdraft/`, VO in `vo/`. Adjust those constants (`SC`, `LIB`, `HERE`) when reusing them.
- **Bundled:** fonts (OFL/Apache) in `fonts/` and the brand logos (`logo_*.png`).
- **Mattes:** regenerate per reaction with rembg. Run `u2net_human_seg` and `u2net` on 720×1280 frames at 30 fps, take the maximum, and save as a uint8 `.npy` at 540×960.
- **VO QA:** `vo_fix.py` downloads a VO line, auto-cuts any garbled preamble, tightens pauses, and verifies the transcript.

## Example configs for each style
| Short | Style | Config / script |
|---|---|---|
| skateboard | Fail Breakdown | `cfg_q_skate.json` |
| wet scooter | Fail Breakdown | `cfg_q_scooter.json` |
| rope swing, beach wave | Step-by-Step Tutorial | `tutq.py rope` / `tutq.py beach` (uses `tutkit.py`, incl. the "Comment the word *Regret*" CTA) |
| ceiling lamp | Dark Studio Coach | `coach_q2.py` (`coach_short.py` adapted: new clip, VO, ramp, exhibits, dialog) |

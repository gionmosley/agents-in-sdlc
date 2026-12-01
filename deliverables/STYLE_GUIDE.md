# Instant Regrets: approved Short styles

**From now on, every Instant Regrets Short or Reel uses one of these three styles, and only these.**
Every other style tried so far (kinetic type, studio + app UI, night-desk rings, grey studio, dark stage,
editorial orange, minimal UI, creator points, podcast) is retired. Those files stay in the repo for reference only.

Pick the style that fits the clip, as described below. Every Short in every style keeps the brand basics:
- the Paper Bag guy as the host, in real reaction video only (no stills);
- the Desmond voiceover;
- the sleek regret meter;
- jokes aimed at objects, never at kids;
- no emojis, no REC/viewfinder overlay, no black-and-white flash at the start.

---

## Style 1: "Fail Breakdown" (the original template)
**Reference:** `shorts_final/instant_regrets_short_knicks.mp4` · **Engine:** `tools/shorts_engines/short_engine.py`

**The beats, in order:**
- an impact flash-forward hook, then a rewind scrub;
- the "watch this" setup reaction, with VO line 1;
- the fail in real time, then a speed-ramped slow-mo where VO line 2 lands on the impact;
- impact frames and a shockwave;
- the flinch reaction;
- the after reaction (facepalm or laughing), with VO line 3;
- the verdict (slow clap or shrug) with the regret meter count-up and slam, and VO line 4;
- a loop back to the first frame.

**No on-screen text** apart from the regret meter.

**Best for:** any single fail with one clear impact. It's the default when unsure.

**Setup:** one JSON config per Short (see `cfg_knicks.json`). It holds:
- the clip, and the run-up, slow-mo start, impact and peak timestamps;
- which reaction fills each slot (before / impact / after / verdict);
- the regret rating and tier;
- four VO files.

Render with `python3 short_engine.py cfg.json`.

---

## Style 2: "Step-by-Step Tutorial"
**Reference:** `shorts_drafts/instant_regrets_short_sign_DRAFT.mp4` · **Engines:** `tools/shorts_engines/tut_short.py` (original), `tutkit.py` (config-driven, any clip)

**The beats:**
- **Hook:** Paper Bag sits in the lower half of the white regret room. On a snap, a fan of past Shorts covers bursts out behind him, with this fail playing in the centre card.
- **Headline:** ink sans with a red *serif-italic* accent ("Failing *this hard?*").
- **Intro:** "how to *instantly regret*", a 3-step checklist card, then a STEP BY STEP slam.
- **Steps:** floating rounded clip cards labelled *Step 1 / Step 2 / Step 3*, each with a red chip. A cursor clicks the obstacle and a red highlight ring appears.
- **Switches:** iOS-style toggles, such as Confidence ON and Dignity OFF.
- **The fail:** the card expands to full screen, with slow-mo and impact.
- **Verdict:** the regret meter.
- **CTA:** "Comment the word *Regret*" with a comment box typing it, or a Follow button.
- **Polish:** purple film flash on every cut, punch-ins on keywords, a lofi bed and UI clicks.

**Best for:** fails with a clear sequence (approach → mistake → aftermath), and "how not to" humour.

---

## Style 3: "Dark Studio Coach"
**Reference:** `shorts_drafts/instant_regrets_short_coach_DRAFT.mp4` · **Engine:** `tools/shorts_engines/coach_short.py` (plus helpers in `kit.py`)

**The beats:**
- **Set:** Paper Bag as a talking head on a moody dark set, with out-of-focus wall art, a plant and a warm backlight.
- **Keyword pops:** **lime** + white, with red accent tabs. One huge keyword is cut in *behind* his head.
- **Halo:** a glowing gold halo tracked around the bag.
- **Cards:** frosted warning cards ("chair stability?").
- **Dialog:** an OS-style dialog ("Run into the stools?" Cancel / Run) where the cursor clicks right before the crash.
- **Transitions:** blind-slat wipes into the B-roll (Exhibit A / Exhibit B), hard 100/115% punch-ins, a whip into the crash, slow-mo impact with bonk and sub-bass.
- **Ending:** slow clap, the regret meter, and the logo.

**Best for:** multi-part fails or "case study" roasts ("If your chair has to meet your kids… your living room is failing"), and longer scripts.

---

## Production notes (all styles)
- **Reactions:** from `reaction_library/` (11 clips). The cutout styles (2 and 3) need a person matte per reaction, regenerated with rembg (u2net_human_seg OR u2net, max of both).
- **Voiceover:** Seed Audio "Desmond" preset (about 0.3 credits per line), or the verified lines in `reaction_library/voiceover/`. Every line is checked with faster-whisper before and after the mix.
- **Judge scorecard:** the `react_10_judge_scorecard` reaction can carry the score on its blank page (`kit.put_score`).
- **Delivery:** 1080×1920, 30 fps, H.264 CRF 20–21, AAC 192k, about 15–24 s.

# Instant Regrets: approved Short styles

**From now on, every Instant Regrets Short or Reel uses one of these four styles, and only these.**
Every other style tried so far (studio + app UI, night-desk rings, grey studio, dark stage,
editorial orange, minimal UI, creator points, podcast) is retired. Those files stay in the repo for reference only.

Pick the style that fits the clip, as described below. Every Short in every style keeps the brand basics:
- the Paper Bag guy as the host, in real reaction video only (no stills). In Style 4 he appears only in the closing reaction;
- the Desmond voiceover (Styles 1–3; Style 4 runs on music and type, with no voiceover);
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

**Square clips:** the B-roll shows the whole square on a blurred copy of itself, with the EXHIBIT labels in the band above (see `coach_u1.py`).

**Clip audio:** mute it when the clip has swearing or someone else's voiceover; the VO, beat and SFX carry the Short.

**Best for:** multi-part fails or "case study" roasts ("If your chair has to meet your kids… your living room is failing"), and longer scripts.

---

## Style 4: "Kinetic Type"
**Reference:** `shorts_drafts/instant_regrets_short_stools_nocards.mp4` · **Engine:** `tools/shorts_engines/kinetic_nocards.py`

**The beats:**
- **Type:** huge condensed cream type (Anton), two short lines per beat (INSTANT / REGRETS, THE CHAIR / SAID NO., ROUND / TWO, FULL / SPEED, STOOLS / UNDEFEATED). Each line slams in on a bar change and drifts with a slight tracked roll.
- **Behind the subject:** only on slow, clearly-separated shots, using a clean person matte (rembg `u2net_human_seg`, small blobs dropped, holes filled, 3-frame median). The type sits high enough that only the head tucks behind the bottom line, so every word stays readable.
- **Fast or busy shots:** the type goes in clear space above the subject, never cut through. If the matte is not clean, do not use the behind effect.
- **Square or landscape clips:** show the whole frame on a blurred, darkened copy of itself, with the type in the clear band above (see `kinetic_r3.py`). Cropping to 9:16 loses the action.
- **No reaction boxes during the clip:** the fail plays clean, with no floating Paper Bag cards.
- **Motion:** speed ramps (slow build, realtime run, slow-mo on the crash), camera-roll and whip-pan transitions on the beat, snap zooms on cuts and an impact punch.
- **Grade:** desaturated film look (lifted blacks, cool shadows, warm highlights), with the plate darkened behind the type.
- **Ending:** Paper Bag cut out on a dark set, slow-clapping under a score line ("FURNITURE 2 – 0"). The regret meter slams on the last clap, with the logo, then a camera roll back into frame 1 so it loops.
- **Audio:** a synthesized 140 BPM trap beat (808s, claps, hat rolls; a muffled intro bar and one beat of silence before the crash), clip audio through the ramps, slide whistle, bonk and whooshes. No voiceover.

**Best for:** short, punchy fails (about 8–12s of clip) with clear beats, where big type carries the joke better than narration.

---

## Production notes (all styles)
- **Reactions:** from `reaction_library/` (11 clips). The cutout styles (2 and 3) need a person matte per reaction, regenerated with rembg (u2net_human_seg OR u2net, max of both).
- **Voiceover:** Seed Audio "Desmond" preset (about 0.3 credits per line), or the verified lines in `reaction_library/voiceover/`. Every line is checked with faster-whisper before and after the mix.
- **Judge scorecard:** the `react_10_judge_scorecard` reaction can carry the score on its blank page (`kit.put_score`).
- **Matte check (Style 4, and any behind-the-subject type):** review a contact sheet of the matte over the frames before rendering. Words must never be split by a body.
- **Delivery:** 1080×1920, 30 fps, H.264 CRF 20–21, AAC 192k, about 15–24 s.

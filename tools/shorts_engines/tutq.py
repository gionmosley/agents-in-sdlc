"""Step-by-Step Tutorial style (approved style 2) for the rope-swing and beach-wave clips."""
import sys, json
import kit as K
import tutkit as T

WD = {int(k): v for k, v in json.load(open(f"{K.SC}/sdraft/vo_words_q.json")).items() if k.isdigit()}
VO = lambda k: f"{K.HERE}/vo/q/q{k}_tight.wav"
S6 = f"{K.HERE}/vo/s/s6_tight.wav"; S6W = [0, 0.66]


def at(k, i, t0): return t0 + WD[k][i][1]


def cta(t0, t1, s6, rating, tier):
    return dict(kind="talk", t0=t0, t1=t1, react=("react_04_slow_clap.mp4", 1.0), react_audio=1.1, comment=s6 + S6W[1],
                meter=(rating, tier, t0 + 0.4, t0 + 2.58))


def rope():
    WF = json.load(open(f"{K.SC}/sdraft/vo_words_rope_fix.json"))
    WR = {9: WF["q9"], 10: WF["q10"], 11: WF["q11"], 12: WF["q12"], 13: WF["q13"]}
    v = {9: 0.25, 10: 3.6, 11: 7.2, 12: 10.6, 13: 15.9}; s6 = 19.75; a = lambda k, i: v[k] + WR[k][i][1]
    return dict(name="rope", clip=K.Clip(f"{K.SC}/uploads/clipQ1.mp4"), card_cy=0.5, total=22.75, impact=12.38, impact_xy=(540, 1150), music_back=15.5,
                ramp=[(3.55, 7.1, 0.5, 1.0), (7.1, 10.5, 1.0, 1.4), (10.5, 11.65, 1.4, 1.7), (11.65, 13.1, 1.7, 2.1), (13.1, 14.6, 2.1, 3.6)],
                vo=[(f"{K.HERE}/vo/q/q{k}_fix.wav", t) for k, t in v.items()] + [(f"{K.HERE}/vo/s/s6_fix.wav", s6)],
                hook=dict(t1=3.55, react=("react_09_popcorn_wait_for_it.mp4", 0.3, None, "m_popcorn"), fan_clip=(0.6, 2.2),
                          lines=[(205, [("Want to land a", "sans", a(9, 0))]), (320, [("rope swing?", "serif", a(9, 4))]), (430, [("HERE'S HOW NOT TO.", "caps", a(9, 6))])]),
                segs=[dict(kind="card", t0=3.55, t1=7.1, react=("react_01_watch_this.mp4", 0.6), label=("Step 1", 3.6), chip=("GRAB THE ROPE", a(10, 2))),
                      dict(kind="card", t0=7.1, t1=10.5, react=("react_07_double_take.mp4", 0.6), label=("Step 2", 7.15), chip=("LET GO EARLY", a(11, 2))),
                      dict(kind="card", t0=10.5, t1=14.5, react=("react_05_cant_watch.mp4", 0.4), label=("Step 3", 10.55), chip=("THE DIRT", a(12, 2)),
                           expand=(11.4, 11.65), toggle_full=("Dirt landing", 11.7, 12.0)),
                      dict(kind="full", t0=14.5, t1=15.5, react=("react_11_mind_blown.mp4", 0.8), react_audio=0.8),
                      dict(kind="talk", t0=15.5, t1=19.6, react=("react_10_judge_scorecard.mp4", 1.2, 7),
                           lines=[(205, [("Regret level", "sans", a(13, 0))]), (320, [("seven.", "serif", a(13, 2))]), (430, [("THE POND STAYED DRY", "caps", a(13, 3))])]),
                      cta(19.6, 22.75, s6, 7, "DRY LANDING")],
                punch=[a(9, 4), a(10, 2), a(11, 4), a(12, 3), a(13, 2), s6 + S6W[1]])


def beach():
    v = {14: 0.25, 15: 3.3, 16: 6.5, 17: 9.8, 18: 14.6}; s6 = 18.05; a = lambda k, i: at(k, i, v[k])
    return dict(name="beach", clip=K.Clip(f"{K.SC}/uploads/clipQ5.mp4"), card_cy=0.5, total=20.85, impact=11.64, impact_xy=(400, 980), music_back=13.3,
                ramp=[(3.2, 6.4, 1.0, 3.6), (6.4, 9.7, 3.6, 5.3), (9.7, 10.55, 5.3, 5.6), (10.55, 11.8, 5.6, 6.0), (11.8, 13.4, 6.0, 8.4)],
                vo=[(VO(k), t) for k, t in v.items()] + [(S6, s6)],
                hook=dict(t1=3.2, react=("react_01_watch_this.mp4", 0.5, None, "m_watch"), fan_clip=(5.0, 7.0),
                          lines=[(205, [("How to ruin a", "sans", a(14, 0))]), (320, [("perfect beach day", "serif", a(14, 4))]), (430, [("STEP BY STEP", "caps", a(14, 7))])]),
                segs=[dict(kind="card", t0=3.2, t1=6.4, react=("react_09_popcorn_wait_for_it.mp4", 0.8), label=("Step 1", 3.25), chip=("LIE DOWN", a(15, 6)),
                           click=(a(15, 6), 270, 530, 320, 130)),
                      dict(kind="card", t0=6.4, t1=9.7, react=("react_07_double_take.mp4", 0.6), label=("Step 2", 6.45), chip=("IGNORE THE OCEAN", a(16, 2))),
                      dict(kind="card", t0=9.7, t1=13.3, react=("react_05_cant_watch.mp4", 0.4), label=("Step 3", 9.75), chip=("THE OCEAN", a(17, 4)),
                           expand=(10.3, 10.55), toggle_full=("Nap mode", 10.6, 10.9)),
                      dict(kind="full", t0=13.3, t1=14.3, react=("react_11_mind_blown.mp4", 0.8), react_audio=0.8),
                      dict(kind="talk", t0=14.3, t1=17.9, react=("react_10_judge_scorecard.mp4", 1.8, 8),
                           lines=[(205, [("Regret level", "sans", a(18, 0))]), (320, [("eight.", "serif", a(18, 2))]), (430, [("THE WAVE WINS", "caps", a(18, 3))])]),
                      cta(17.9, 20.85, s6, 8, "WAVE WINS")],
                punch=[a(14, 4), a(15, 6), a(16, 2), a(17, 4), a(18, 2), s6 + S6W[1]])


def mattress():
    WF = json.load(open(f"{K.SC}/sdraft/vo_words_r.json")); WR = {k: WF[str(k)] for k in (9, 10, 11, 12, 13)}
    v = {9: 0.25, 10: 3.45, 11: 7.6, 12: 12.1, 13: 16.9}; s6 = 20.55; a = lambda k, i: v[k] + WR[k][i][1]
    return dict(name="mattress", clip=K.Clip(f"{K.SC}/uploads/clipR1.mp4"), card_cy=0.32, total=23.4, impact=14.4, impact_xy=(560, 900), music_back=16.6,
                ramp=[(3.35, 7.5, 0.0, 2.0), (7.5, 12.0, 1.9, 3.4), (12.0, 13.35, 3.4, 3.75), (13.35, 14.4, 3.75, 4.25), (14.4, 15.6, 4.25, 5.6)],
                vo=[(f"{K.HERE}/vo/r/r{k}_fix.wav", t) for k, t in v.items()] + [(f"{K.HERE}/vo/s/s6_fix.wav", s6)],
                hook=dict(t1=3.35, react=("react_09_popcorn_wait_for_it.mp4", 0.3, None, "m_popcorn"), fan_clip=(0.4, 2.4),
                          lines=[(165, [("Moving a mattress", "sans", a(9, 0))]), (262, [("alone?", "serif", a(9, 3))]), (338, [("HERE'S HOW NOT TO.", "caps", a(9, 4))])]),
                segs=[dict(kind="card", t0=3.35, t1=7.5, react=("react_01_watch_this.mp4", 0.6), label=("Step 1", 3.4), chip=("LIFT LIKE A SAIL", a(10, 2))),
                      dict(kind="card", t0=7.5, t1=12.0, react=("react_07_double_take.mp4", 0.6), label=("Step 2", 7.55), chip=("SPIN AROUND", a(11, 2))),
                      dict(kind="card", t0=12.0, t1=15.6, react=("react_05_cant_watch.mp4", 0.4), label=("Step 3", 12.05), chip=("LET IT LEAD", a(12, 2)),
                           expand=(13.1, 13.35), toggle_full=("Mattress mode", 13.4, 13.7)),
                      dict(kind="full", t0=15.6, t1=16.6, react=("react_11_mind_blown.mp4", 0.8), react_audio=0.8),
                      dict(kind="talk", t0=16.6, t1=20.4, react=("react_10_judge_scorecard.mp4", 1.2, 6),
                           lines=[(205, [("Regret level", "sans", a(13, 0))]), (320, [("six.", "serif", a(13, 2))]), (430, [("THE MATTRESS WINS", "caps", a(13, 3))])]),
                      cta(20.4, 23.4, s6, 6, "MATTRESS WINS")],
                punch=[a(9, 2), a(10, 2), a(11, 2), a(12, 4), a(13, 2), s6 + S6W[1]])


def minibike():
    WF = json.load(open(f"{K.SC}/sdraft/vo_words_r.json")); WR = {k: WF[str(k)] for k in (29, 30, 31, 32, 40)}
    v = {29: 0.25, 30: 4.1, 31: 7.7, 32: 11.2, 40: 16.4}; s6 = 21.15; a = lambda k, i: v[k] + WR[k][i][1]
    return dict(name="minibike", clip=K.Clip(f"{K.SC}/uploads/clipT2c.mp4"), card_cy=0.5, total=24.0, impact=14.12, impact_xy=(540, 960), music_back=16.2,
                ramp=[(4.0, 7.6, 1.4, 3.2), (7.6, 11.1, 4.9, 8.2), (11.1, 12.85, 8.2, 8.9), (12.85, 14.3, 8.9, 9.3), (14.3, 15.2, 9.3, 9.9)],
                vo=[(f"{K.HERE}/vo/r/r{k}_fix.wav", t) for k, t in v.items()] + [(f"{K.HERE}/vo/s/s6_fix.wav", s6)],
                hook=dict(t1=4.0, react=("react_09_popcorn_wait_for_it.mp4", 0.3, None, "m_popcorn"), fan_clip=(8.3, 9.9),
                          lines=[(165, [("Got a mini bike", "sans", a(29, 0))]), (262, [("and a backyard?", "serif", a(29, 4))]), (338, [("HERE'S HOW NOT TO RIDE IT.", "caps", a(29, 7))])]),
                segs=[dict(kind="card", t0=4.0, t1=7.6, react=("react_01_watch_this.mp4", 0.6), label=("Step 1", 4.05), chip=("SMILE FOR THE CAMERA", a(30, 4))),
                      dict(kind="card", t0=7.6, t1=11.1, react=("react_07_double_take.mp4", 0.6), label=("Step 2", 7.65), chip=("DO A LAP", a(31, 2))),
                      dict(kind="card", t0=11.1, t1=15.2, react=("react_05_cant_watch.mp4", 0.4), label=("Step 3", 11.15), chip=("FENCE = BRAKES", a(32, 4)),
                           expand=(12.6, 12.85), toggle_full=("Brakes", 12.9, 13.2)),
                      dict(kind="full", t0=15.2, t1=16.2, react=("react_11_mind_blown.mp4", 0.8), react_audio=0.8),
                      dict(kind="talk", t0=16.2, t1=21.0, react=("react_10_judge_scorecard.mp4", 1.2, 7),
                           lines=[(205, [("Regret level", "sans", a(40, 0))]), (320, [("seven.", "serif", a(40, 2))]), (430, [("THE FENCE HAS A DOOR NOW", "caps", a(40, 3))])]),
                      cta(21.0, 24.0, s6, 7, "FENCE HAS A DOOR")],
                punch=[a(29, 3), a(30, 4), a(31, 2), a(32, 4), a(40, 2), s6 + S6W[1]])


def firework():
    WF = json.load(open(f"{K.SC}/sdraft/vo_words_r.json")); WR = {k: WF[str(k)] for k in (49, 50, 51, 52, 53)}
    v = {49: 0.25, 50: 3.6, 51: 7.1, 52: 10.3, 53: 15.6}; s6 = 18.75; a = lambda k, i: v[k] + WR[k][i][1]
    return dict(name="firework", clip=K.Clip(f"{K.SC}/uploads/clipU5.mp4"), card_cy=0.45, total=21.6, impact=13.76, impact_xy=(540, 900), music_back=15.4,
                ramp=[(3.5, 7.0, 0.3, 2.6), (7.0, 10.2, 2.6, 4.0), (10.2, 11.9, 5.0, 6.2), (11.9, 12.65, 6.2, 6.6), (12.65, 13.9, 6.6, 7.05), (13.9, 14.4, 7.05, 7.6)],
                vo=[(f"{K.HERE}/vo/r/r{k}_fix.wav", t) for k, t in v.items()] + [(f"{K.HERE}/vo/s/s6_fix.wav", s6)],
                hook=dict(t1=3.5, react=("react_09_popcorn_wait_for_it.mp4", 0.3, None, "m_popcorn"), fan_clip=(6.4, 7.4),
                          lines=[(165, [("Got a firework", "sans", a(49, 0))]), (262, [("and a backyard?", "serif", a(49, 3))]), (338, [("HERE'S HOW NOT TO DO IT.", "caps", a(49, 6))])]),
                segs=[dict(kind="card", t0=3.5, t1=7.0, react=("react_01_watch_this.mp4", 0.6), label=("Step 1", 3.55), chip=("LIGHT THE FUSE", a(50, 2))),
                      dict(kind="card", t0=7.0, t1=10.2, react=("react_07_double_take.mp4", 0.6), label=("Step 2", 7.05), chip=("RUN", a(51, 2))),
                      dict(kind="card", t0=10.2, t1=14.4, react=("react_05_cant_watch.mp4", 0.4), label=("Step 3", 10.25), chip=("GO BACK TO CHECK", a(52, 2)),
                           expand=(12.4, 12.65), toggle_full=("Safe distance", 12.7, 13.0)),
                      dict(kind="full", t0=14.4, t1=15.4, react=("react_11_mind_blown.mp4", 0.8), react_audio=0.8),
                      dict(kind="talk", t0=15.4, t1=18.6, react=("react_10_judge_scorecard.mp4", 1.2, 8),
                           lines=[(205, [("Regret level", "sans", a(53, 0))]), (320, [("eight.", "serif", a(53, 2))]), (430, [("THE FIREWORK WINS", "caps", a(53, 3))])]),
                      cta(18.6, 21.6, s6, 8, "FIREWORK WINS")],
                punch=[a(49, 2), a(50, 2), a(51, 2), a(52, 2), a(53, 2), s6 + S6W[1]])


if __name__ == "__main__":
    s = T.Tut({"rope": rope, "beach": beach, "mattress": mattress, "minibike": minibike, "firework": firework}[sys.argv[1]]())
    if sys.argv[2] == "--preview":
        s.preview([float(x) for x in sys.argv[4:]], sys.argv[3])
    else:
        s.render(sys.argv[2]); print("done", sys.argv[2])

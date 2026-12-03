"""Build the Instant Regrets upload kit: one HTML page (copy buttons on every field) + one plain-text file,
from packages.json. Covers are shrunk to small JPEGs published next to the page.
Usage: python3 build_kit.py   (reads packages.json next to this file, writes kit/index.html, kit/covers/*.jpg, kit/upload_kit.txt)"""
import json, os, html
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "kit"); os.makedirs(os.path.join(OUT, "covers"), exist_ok=True)
DATA = json.load(open(os.path.join(HERE, "packages.json")))

# platform limits shown next to each field (characters)
LIM = {"yt_title": 100, "yt_desc": 5000, "yt_tags": 500, "tt_caption": 2200, "ig_caption": 2200, "comment": 500}


def cover(v):
    src = v.get("cover")
    if not src or not os.path.exists(src): return None
    name = f"{v['id']}.jpg"; dst = os.path.join(OUT, "covers", name)
    im = Image.open(src).convert("RGB"); im.thumbnail((360, 640), Image.LANCZOS); im.save(dst, quality=82)
    return f"covers/{name}"


def field(label, text, lim=None, note=None, mono=False):
    t = html.escape(text)
    meta = f'<span class="count" data-lim="{lim}">{len(text)}/{lim}</span>' if lim else f'<span class="count">{len(text)} chars</span>'
    n = f'<p class="note">{html.escape(note)}</p>' if note else ""
    return (f'<div class="field"><div class="fhead"><span class="flabel">{html.escape(label)}</span>{meta}'
            f'<button class="copy" type="button" aria-label="Copy {html.escape(label)}">Copy</button></div>'
            f'<pre class="ftext{" mono" if mono else ""}">{t}</pre>{n}</div>')


def platform_yt(v):
    y = v["yt"]; out = []
    for i, t in enumerate(y["titles"], 1):
        out.append(field(f"Title option {i}" + (" (recommended)" if i == 1 else ""), t, LIM["yt_title"]))
    out.append(field("Description", y["description"], LIM["yt_desc"]))
    out.append(field("Tags (paste into the Tags box)", ", ".join(y["tags"]), LIM["yt_tags"], mono=True))
    out.append(field("Pinned comment", y["pinned"], LIM["comment"]))
    return "".join(out)


def platform_tt(v):
    t = v["tt"]; cap = t["caption"] + "\n\n" + " ".join(t["hashtags"])
    return field("Caption + hashtags", cap, LIM["tt_caption"]) + field("Pinned comment", t["pinned"], LIM["comment"])


def platform_ig(v):
    g = v["ig"]; cap = g["caption"] + "\n\n" + " ".join(g["hashtags"])
    return (field("Caption + hashtags", cap, LIM["ig_caption"], note="Instagram allows up to 5 hashtags per post.")
            + field("Pinned comment", g["pinned"], LIM["comment"]))


def card(v, k):
    c = cover(v)
    img = f'<img class="cover" src="{c}" alt="Cover for {html.escape(v["name"])}" width="180" height="320" loading="lazy">' if c else ""
    vid = html.escape(v["id"])
    tabs = "".join(f'<button class="tab{" on" if i == 0 else ""}" type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" '
                   f'data-p="{p}">{lab}</button>' for i, (p, lab) in enumerate((("yt", "YouTube"), ("tt", "TikTok"), ("ig", "Instagram"))))
    return f'''
<section class="video" id="{vid}">
  <div class="vhead">
    <span class="no">#{k:02d}</span>
    <h2>{html.escape(v["name"])}</h2>
    <span class="style">{html.escape(v["style"])}</span>
  </div>
  <div class="vbody">
    <div class="side">{img}<p class="file">{html.escape(v.get("file", ""))}</p></div>
    <div class="main">
      <div class="tabs" role="tablist">{tabs}</div>
      <div class="panel" data-p="yt">{platform_yt(v)}</div>
      <div class="panel" data-p="tt" hidden>{platform_tt(v)}</div>
      <div class="panel" data-p="ig" hidden>{platform_ig(v)}</div>
    </div>
  </div>
</section>'''


def page():
    vids = DATA["videos"]
    chips = "".join(f'<a class="chip" href="#{html.escape(v["id"])}">{html.escape(v["name"])}</a>' for v in vids)
    cards = "".join(card(v, i + 1) for i, v in enumerate(vids))
    return TEMPLATE.replace("{{CHIPS}}", chips).replace("{{CARDS}}", cards).replace("{{COUNT}}", str(len(vids)))


def txt():
    L = ["INSTANT REGRETS: UPLOAD KIT", "=" * 60, ""]
    for i, v in enumerate(DATA["videos"], 1):
        y, t, g = v["yt"], v["tt"], v["ig"]
        L += [f"#{i:02d}  {v['name']}  ({v['style']})", f"File: {v.get('file', '')}", "-" * 60, "", "YOUTUBE SHORTS"]
        for j, ti in enumerate(y["titles"], 1): L.append(f"Title {j}: {ti}")
        L += ["", "Description:", y["description"], "", "Tags:", ", ".join(y["tags"]), "", "Pinned comment:", y["pinned"], "",
              "TIKTOK", "Caption:", t["caption"] + "\n\n" + " ".join(t["hashtags"]), "", "Pinned comment:", t["pinned"], "",
              "INSTAGRAM REELS", "Caption:", g["caption"] + "\n\n" + " ".join(g["hashtags"]), "", "Pinned comment:", g["pinned"], "", "=" * 60, ""]
    return "\n".join(L)


TEMPLATE = open(os.path.join(HERE, "template.html")).read()
open(os.path.join(OUT, "index.html"), "w").write(page())
open(os.path.join(OUT, "upload_kit.txt"), "w").write(txt())
print("built", len(DATA["videos"]), "videos")

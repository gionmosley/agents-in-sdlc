# Upload kit (YouTube Shorts, TikTok, Instagram Reels)

Copy-ready upload copy for every Instant Regrets Short. For each platform, each Short has:
- **YouTube:** 3 title options (first one recommended), an SEO description, a tags list and a pinned comment.
- **TikTok:** a caption with hashtags and a pinned comment.
- **Instagram:** a caption with hashtags and a pinned comment.

| File | What it is |
|---|---|
| `index.html` | The page, with a Copy button on every field and character counts against each platform's limit. It's published as a private artifact. |
| `upload_kit.txt` | The same content as plain text. |
| `packages.json` | The source data. Add a Short here and run `build_kit.py` to rebuild both files. |

**Rules followed:**
- 5 hashtags per platform. Instagram caps posts at 5.
- No emojis, no made-up stats, no links.
- Jokes stay on the object, never on the person, and especially not on kids.

# Shorts covers v4 (Instant Regrets standard)

The scripts behind `deliverables/shorts_thumbnails/`: minimal, sleek and modern, 1080×1920.

- **Base and helpers:** `thumbs_v4.py` holds the 5 designs (duotone split, big number, floating card, spotlight, before/during/regret strip). It uses `thumbs_v2.py` for frame grabs and the Paper Bag pose cutouts in `thumbs_src/`.
- **Batches:** each batch adds its Shorts to the `SH` table: accent colour, one-line headline, tier word, rating, and frame times. See `thumbs_v4_new.py`, `thumbs_v4_batch3.py` and `thumbs_v4_batch4.py`.
- **Paths:** clips are read from `uploads/` next to the scripts, and covers are written to `deliverables/shorts_thumbnails/`. Adjust `UP` and `OUT` when reusing.

Fonts: Poppins (logo typeface) and Anton, both under the SIL Open Font License.

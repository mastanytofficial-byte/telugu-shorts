# Factverse Telugu previews

This branch generates review files only. The preview job can read the repository and use Google Telugu speech. It has no YouTube credentials, publication step, schedule or state commit. The existing daily job is restricted to main on this branch.

## Audition

Pushes that change the preview directory or preview workflow on the test branch run the suite. Download the Factverse-Telugu artifact from the successful Actions run within seven days. Each episode includes a vertical MP4, cover, verbatim speech SRT and JSON with source, timing and short display captions. The illustrations are explanatory diagrams. Sizes in the lineup are scaled by diameter. The orbit and spin illustrations are schematic.

Run the following from the repository root on Ubuntu with ffmpeg, fonts-noto-core, fonts-dejavu-core, Python 3, Pillow with RAQM, NumPy and Node 20 or later. Only the render command needs GOOGLE_TTS_API_KEY. Live source checks require internet access.

```sh
node --test preview-quality.test.js
python3 -m unittest discover -s factverse -v
python3 factverse/preview.py --verify
python3 factverse/preview.py --render
```

Use `--verify --mode next --seen price venus` to pick one unused topic based on the read-only production history and previously previewed slugs. Pass the accumulated slugs on subsequent runs. The default suite deliberately includes the previously published price topic as a regression case. It also includes Venus and an available planet-size comparison.

## Evidence and coverage

- The price comparison uses an illustrative shirt and prices. The study concerns reference prices and perceived value. The script makes no medical or experimental percentage claim.
- The Venus script distinguishes a full spin from a trip around the Sun. It makes no sunrise-to-sunrise claim.
- These two scripts have reviewed fingerprints in reviewed.json. When editing, recheck all sentences, amounts, labels, Telugu and the shots before updating their digests. A digest detects edits. It cannot establish factual correctness.
- discovery.py reads NASA equatorial diameters in kilometres, checks units and plausible ranges, and computes the comparison and illustration from the same data. It supports Jupiter, Saturn, Uranus and Neptune with an Earth reference. Unsupported or inconsistent data stops the new story. The two reviewed scripts may be auditioned with a visible reviewed-copy-only status in the JSON if their sources cannot be reached. Next-topic mode requires a live match.
- Titles, source, spoken words, display captions, timings, audio levels, the final prompt and all numbers need editorial review before any release. A transcript or an HTTP success alone cannot establish correct pronunciation.
- The preview path uses no Groq, stock search or third-party image generation. Additional subject families need their own source checks, narration and shot designs. The separate legacy JS changes address parsing, request sizes, closing timing and missing media. Their tests use a mocked model. The legacy model review and media metadata filters do not establish factual correctness or semantic visual matching. Do not treat the legacy path as the verified preview pipeline.

No merge or production cutover is part of this test.

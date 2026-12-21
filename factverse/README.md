# Factverse Telugu preview

The test branch renders review copies for the editor to check. This public repository contains the reviewed scripts and voice recordings. GitHub Actions makes the review artifact available to signed-in readers of the repository for seven days. The preview job has read-only repository access. It has no schedule, YouTube client, upload credentials or production state writes.

## Review a change

A push to the preview branch that changes the workflow, the renderer or its listed JS inputs runs the checks and creates the Factverse-Telugu artifact. The three regular regression examples are price, Venus and Jupiter. Each includes a vertical MP4, a cover, a verbatim SRT and JSON containing the source, finding, timing, voice, short captions, decoded picture checks and audio levels. Use the MP4 by itself to review the single on-screen caption layer.

Run from the repository root on Ubuntu with g++, FFmpeg, Node, Python 3, NumPy, Pillow with RAQM and WebP, fonts-noto-core and fonts-dejavu-core. The workflow lists the packages. No service key is needed to test or render.

```sh
g++ -std=c++17 -O3 -shared -fPIC factverse/globe.cpp -o factverse/globe.so
python3 factverse/materials.py
node --test preview-quality.test.js
python3 -m unittest discover -s factverse -v
python3 factverse/preview.py --verify
python3 factverse/preview.py --render
```

Use `--verify --mode next` followed by `--render` to preview a single unused topic. Selection reads used topics, titles and recent runs from state.json and skips episode JSONs already in the local previews folder. Use `--seen price venus` on the verification command to carry over history from another checkout. The suite intentionally repeats its examples. A new verification discards any previous plan. A plan expires in an hour and is consumed once.

## What the checks cover

- Price uses the [reference price study](https://pubmed.ncbi.nlm.nih.gov/20923048/). Both shirts, ₹999 and ₹2,000 are illustrations. The script says that a comparison can change perceived value.
- [NASA's Venus facts](https://science.nasa.gov/venus/venus-facts/) distinguish the time for one orbit from a full rotation relative to the stars. The 18-day difference uses rounded Earth days. The script never equates rotation with sunrise to sunrise.
- The [NASA planet size table](https://science.nasa.gov/solar-system/planet-sizes-and-locations-in-our-solar-system/) gives equatorial diameters. For Jupiter, Saturn, Uranus and Neptune the same kilometre values drive the rounded Telugu answer, planet sizes, line of Earths and sound cues. The comparisons model the width of each globe, excluding rings. Distances, lighting, velocities and the orbit diagram are illustrative.
- The comparison opens with a guess. Jupiter and Saturn add two groups of Earths in time with the recorded Telugu phrases. The smaller planets use three rapid individual steps. A final cue shows the answer. A missing or poorly spaced onset stops the render. Review the count_events in the JSON to see the actual frames.
- A close-up of the two edges ends each comparison. For Jupiter, 142,984 − 11 × 12,756 leaves 2,668 km, spoken as about 2,700 km. Neptune shows an overhang instead of a gap. Tests check both edges throughout the closing shot across all four planets. Normal preview runs render Jupiter as the comparison example.
- Source text and measurements must match live data. A changed fact, unreviewed script, mismatched audio, unsupported subject, missing image or unavailable reference stops the preview. The editor checks meaning and pronunciation before updating reviewed.json. Hashes protect an existing review against accidental changes.
- Original Telugu readings made with Google Cloud Text-to-Speech are stored in deduplicated Opus tracks. The text, voice and rate identify each cue. The reviewed index fixes sample boundaries and file digests. Only the optional audition.py command requests new audio with GOOGLE_TTS_API_KEY. New readings must be heard and packed into the cue index before use.
- The first shot must finish within two seconds. Each scene lasts as long as its audio and a short pause. The score follows the same timeline and ducks under voice. Tests cover six episodes, timing, script structure, cue order, duplicate history, answer placement and missing media. The encoder checks every decoded frame for contrast and each scene for motion inside the picture. After encoding, it compares each speech segment with the original track, checks the last 440 ms of the spoken ending separately, and measures the closing pause, duration, loudness and true peak. Output is staged until the batch succeeds.
- The archived JS checks cover duplicate lines, long openings, mixed digit spellings, mismatched named planets, missing scenes and invalid closing times. Their tests use a mock model. These comparison animations are a separate design study. See ../daily/README.md for the automated pipeline and its tests.

## Art and sound

The store uses an original Blender shirt from props/tee.py, rendered once as tee.webp. The register, price tags, star fields, Sun, score and effects are generated locally. Planet textures by [Solar System Scope](https://www.solarsystemscope.com/textures/) are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The shader maps, recolors, lights and animates them. Credits appear in the end card and MP4 metadata. Downloaded maps must match materials.json.

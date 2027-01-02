# Factverse 3D Telugu previews

The [rice and fish field preview](paddy/README.md) follows one rural scene with a single Telugu narrator, short Roman Telugu captions and natural effects. The test branch checks this version separately.

## Earlier character previews

The three earlier 9:16 explainers are archived here. A viewer sees an everyday puzzle, watches the parts move in a cutaway, makes a prediction, then sees the answer. The models illustrate the mechanism. Timing, distances and water volumes are illustrative.

| Topic | Visual test |
| --- | --- |
| Ball float valve | Holding the float high keeps the piston seated even with a low water level. Releasing it opens the valve. |
| Water siphon | The flow stops when the discharge reaches the source level, resumes below it and breaks when air reaches the inlet. |
| Sugar mill | Follow cane fibre to the boiler, then follow exhaust steam back to the juice. See the vapour from juice heat a second vessel, and see the basket retain crystals. |

## One cane, two paths

In the mill episode, Chitti asks whether the cane that sweetens her tea could also help power the bulb overhead. At the rollers, juice drains away while bagasse travels along a belt. The two paths meet again at a heat exchanger. Amber liquid travels inside tubes and steam heats the tubes from outside. The first effect supplies vapour to the next effect at lower pressure. The spinning basket separates crystals from syrup.

The mill is a simplified example with a back-pressure turbine. Two effects illustrate a longer train. The second quantity in the quiz refers to 100 kg of as-produced bagasse. The 300 kg estimate refers to a tonne of incoming cane. Values vary with the crop and mill. The bulb represents a possible grid connection. The film does not track a particular customer's electricity or show a complete process design.

- [Malegaon cooperative mill, executive summary](https://mpcb.gov.in/sites/default/files/public_hearing/exe_summary/2020-04/English_Summary_Malegaon_15102018.pdf) covers the steam path, electricity export and the water balance at 28.5% bagasse on cane with 50% moisture.
- [Sugarcane processing, US EPA, section 9.10.1.1](https://www.epa.gov/sites/production/files/2020-10/documents/c9s10-1a.pdf) describes multiple-effect evaporation, seeding, crystal growth and separation.

## Dialogue and timing

Chitti bets she can stop the flow without touching the pipe. Bujji wonders whether the siphon will drain her tank. These are original animated characters. Each cue specifies the host or guest. A separate Telugu voice reads each role, with the guest name on screen. The guest's mouth motion uses the final dialogue amplitude. It does not infer phonemes. Wing and fin motion are modeled in 3D.

The predictions about flow, remaining water and bagasse moisture have an on-screen A/B choice, a short countdown and a later reveal. These prompts are part of the video. No tap or vote is recorded. The mix uses a new original instrumental loop in chase.opus, ducked during speech. No music or video from reference clips is bundled.

## Run locally from the repository root

Use Python 3.12 with NumPy 2.2.6 and Pillow 11.3.0 with RAQM, Node 20+, g++, FFmpeg with libx264, Noto Sans Telugu Bold and DejaVu Sans Bold. The workflow installs them on Ubuntu. Supply GOOGLE_TTS_API_KEY through the environment for new voice recordings or restore the matching narration artifact under work/takes.

```sh
export OPENBLAS_NUM_THREADS=1
g++ -std=c++17 -O3 -ffast-math -march=native studio/scene.cpp -o studio/scene
python3 studio/voice.py float siphon mill
python3 studio/test_studio.py -v
python3 studio/edit.py float siphon mill
node studio/rehearse.js
node studio/rehearse.js --next
```

Each work/preview/<episode> directory contains short.mp4, short.srt, cover.jpg and review.json. The review binds the decoded MP4 to the script, run, subtitle cues, cover and audio measurements. A new render clears any old review first. A failed check stops artifact delivery. A voice match detects damaged edits, not a mispronunciation in a source take. Audition fresh speech and review facts and scenes before any release.

## Extending the catalogue

- Review both references, write 35 two-line Telugu cues in six sections and define the matching mechanism and cue order. Store both URLs with the story in episodes. Set the host voice, guest name and guest voice. Specify the speaker on every line. Define the prediction, two options, correct answer index and reveal key together in edit.py.
- Register the new model in scene.cpp, the expected motion in review.py and its tests in test_studio.py. Add the episode to the preview matrix.
- Record the raw JSON SHA-256 and the canonical script fingerprint from voice.py in catalogue.json only after reviewing the story and sources. Use the takes.json digest to match the exact recordings. Audition the full dialogue before publication. Unrecognized or changed definitions stop before synthesis. If the recording artifact expires, the test job can produce a fresh preview with the channel voice provider.
- The preview matrix renders all three examples by default. Start the commit subject with [mill] to render just the new mill while testing all three models. The offline selector skips known titles, topics, sources and used IDs and returns skip on exhaustion or an uncertain prior delivery. Rehearsals operate in memory on the branch snapshot. They do not advance the channel queue.

## Release boundary

The test-only workflow has no timer, YouTube credentials or live client. Its only external publication is the expiring GitHub preview artifact. The simulated receiver checks the full stream, private metadata, duplicate suppression and loss of the acknowledgement. The normal daily uploader rejects this preview format. A future live rollout needs separate approval, persistent reservations, a current channel history check and a production review path for the longer format. No fallback to an unrelated scene or a previous episode.

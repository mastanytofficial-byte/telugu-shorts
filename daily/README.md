# Factverse Telugu daily previews

This branch is for review. The Node entry point accepts only previews. It never constructs a YouTube client. The separate read-only workflow runs on changes to the test branch and checks that both history files stay untouched. The main workflow remains separate. Do not deploy this branch as a replacement for the current schedule. Enabling a live channel needs a separately reviewed integration.

## What to watch

Use the MP4 on its own. The Telugu text is already visible. Each sample directory also contains the cover, a verbatim SRT and a review report. The report identifies the source URL, sentence digests, shot timing, stock credits, models, clip scores, mix levels and file hashes. The video is a 720 × 1280 H.264 short with AAC audio. GitHub Actions retains preview artifacts for five days. Readers of the public repository may have access to them.

- `npm start -- --preview next` reads the current rotation and generates a new story from live evidence, trying other topics if checks fail.
- `npm start -- --preview animal --fresh` builds a new story on an unused subject in that category. This mode excludes the named regression examples.
- `npm start -- --preview ocean food animal human_body` uses fixed Telugu regression scripts tied to live sources. These let an editor compare the same pronunciation, clips and timings across revisions. None is a fallback for failed writing. The illustrated inserts depend on a matching script.
- `factverse/` also contains separately designed comparison animations, including the Jupiter width example. Those use their own art, measurements and reviewed readings.

The supported rotation is mindblowing, psychology, earth_space, animal, money, history, human_body, technology, food and ocean.

## Review process

1. Choose a subject while checking recent topics and sources. Read an approved URL, remove used evidence and select a connected passage. The catalogue includes public agencies, universities and general reference articles. Each new story uses one article. Multiple sentence references do not count as independent sources.
2. Ask the writer for a question, a visible explanation and an answer in spoken Telugu. Validate the six short lines, source links, repetition and layout. A different model translates the actual lines back to English and identifies the answer in the script while checking support, clarity, safety and originality. New stock queries must include the topic and match its visual features. Failed checks lead to bounded revisions or a different topic.
3. Find six different Pexels clips and rank their frames using a locally running, hash-checked CLIP model. Exclude previously recorded media. Recheck the visible area of three frames in every encoded shot. Replace broken, static or mismatched shots when alternatives are available.
4. Build the timeline from actual speech samples. Fit captions through Telugu font shaping, place them above the bottom controls, and lower the original music behind speech. Check the decoded video, loudness, peak, each speech segment and all caption timestamps.
5. A separate Node check validates the files against the report, run and history. Tests simulate submissions in temporary directories. A missing or failed check leaves no new approved report for that story.

The draft check exercises the writer and independent reviewer across three separate subjects. It reports the number that made it to editorial review. If none pass, the run fails before creating any new sample. The three writing exercises specify a question, shot cues and source anchors. On those subjects the writer drafts Telugu using the evidence selected for each line. It cannot supply its own references or replace the visual plan. The reader checks each line beside its source. This is a guided writing test. Other topics without an outline still require independent review. All unapproved scripts remain on hold. Editorial-only changes rerun the writing checks, tests and ten source checks without regenerating unrelated stock footage or narration. Changes to the renderer trigger the six full previews.

Fresh free-form scripts carry a mandatory editorial hold in the test harness. Numeric profiles use measurement checks and all output on the branch is preview-only. Automated review can miss a subtle mistranslation or an inaccurate article. Visual similarity tests do not prove that a specific action occurred. Check the pronunciation, conclusion, image sequence and any qualifiers before considering activation.

## Ending checks in version 5

The opening must be a question. The final line must complete the thought with a spoken predicate. For generated stories the independent reviewer must quote the answer from line six, check its connection with the previous line and identify the visible result. A measured story is rebuilt from its original units before recording.

All three sampled frames of the last shot must match its own cue. The wider subject cannot rescue that shot. Specific ambiguous scenes also require matching stock descriptions. The audio check compares the final 440 ms of voiced sound with the approved narration and requires 0.60–1.02 seconds of room after it. This detects an audio cut during mixing, but does not establish that a speech provider pronounced the last word correctly. Keep the separate listening check.

## Running checks on Ubuntu

Install Node.js 20 and run from the repository root. The install script uses sudo for system packages. It builds a virtual environment and downloads the pinned local model. The tests below need no private credentials.

```sh
npm ci --omit=dev --ignore-scripts
bash daily/install.sh
node --test daily/release.test.js
.venv/bin/python -m unittest discover -s daily -v
.venv/bin/python daily/sources.py
```

Some animal and ocean profiles expose typed measurements. For those the renderer parses the source fields, validates units, computes the comparison and builds Telugu speech and graphics from the same values. This path uses reviewed sentence patterns. Any changed label, inconsistent range or repeated record stops the candidate. Other subjects use the writer and reviewer.

For real samples the preview job supplies PEXELS_API_KEY and GOOGLE_TTS_API_KEY. Fresh scripts also use GROQ_API_KEY. Supply them through the environment only. Never put credentials in a sample or report. A provider outage, quota exhaustion or an inadequate source may prevent a preview. Inspect the first rejection in the run log and the individual output folders before repeating a job.

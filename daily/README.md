# Factverse Telugu daily shorts

The daily workflow on main runs at 07:30 and 14:30 UTC (13:00 and 20:00 IST). A manual run of that workflow on main can also publish. A push, a test branch run and an attempt to rerun an old job cannot publish. The npm entry point only creates previews.

## From article to YouTube

1. Read the current rotation, recent scripts, sources, media IDs and unresolved submissions. Start with the due category. If a candidate fails, try other eligible topics within the time and request limits. The ten categories are mindblowing, psychology, earth_space, animal, money, history, human_body, technology, food and ocean.
2. Fetch an article from the catalogue. Each story uses one live article. Check at least two separate source passages or structured fields. Previously reviewed Telugu sequences require their corresponding passages to match again. Measurement stories recalculate the units, illustrations and narration from the same inputs. Other scripts require a separate reading with six translations and a quoted answer. Never transfer a preview approval into a scheduled run.
3. Record six complete Telugu lines. Align captions and cuts to the speech. Rank Pexels clips with a pinned local visual model, check three decoded frames per shot and replace mismatched clips where possible. The final picture must match the answer directly. Decode the MP4 to check its timeline, motion, contrast, loudness, peak, each original voice segment, the last 440 ms of speech and a 0.60–1.02 second hold.
4. Compare the actual caption pixels against the shaped Telugu text for all six shots and at the last frame. Groq receives the final audio for Telugu transcription and a contact sheet with all six shots and three extra moments from the ending with the script and corresponding evidence for a separate review. Check the transcription in order, including the final word. A rejection, missing check or unavailable required service prevents release of that candidate. Automated checks can miss a subtle translation, pronunciation or source error and can also reject valid footage.
5. Validate the report, media hashes, subtitle times, run, commit and channel history. Pass the report digest to an isolated publishing step. That step receives the YouTube credentials and checks the same files again. No other production step needs them.
6. Push a reservation under daily-pending before one YouTube insert. Save a confirmed video ID, source, script, media and check results to state.json and retire that reservation together. A custom thumbnail failure after confirmation does not cause another upload. The legacy last-article.json is preserved. The current source is in the description and the corresponding recentRuns entry.

## When a job stops

- If no candidate passed, inspect the HELD lines. A later run can try another topic. There is no upload of an older render and no automatic switch to the old generator.
- If a submission is uncertain, the reservation excludes the affected topic, source and clips across runners. Compare the logged ID, time and title with YouTube Studio before reconciling. If the video exists, record the confirmed release in history and remove its reservation in one commit. If the request definitively never created a video, remove only its reservation. Never retry an ambiguous insert.
- Git retries are confined to saving the result. A newer head at reservation time blocks submission. A subsequent scheduled job reads the latest main history.

## Rehearsals

The read-only test branch workflow checks all ten source bindings and runs the same producer twice on isolated history. It uses local Git remotes and a fake YouTube client to exercise reservation, file tampering, duplicates, exactly one insert per short and history updates. The short, SRT, cover and report are retained in the public test workflow for five days. A rehearsal does not verify a live YouTube response.

Run the offline checks after installing the dependencies on Ubuntu.

```sh
npm ci --omit=dev --ignore-scripts
bash daily/install.sh
node --test daily/*.test.js
.venv/bin/python -m unittest discover -s daily -v
```

For a preview, supply PEXELS_API_KEY, GOOGLE_TTS_API_KEY and GROQ_API_KEY in the environment. The preview commands below write only to samples. They omit final release approval.

```sh
npm start -- --preview food ocean
npm start -- --preview animal --fresh
npm start -- --preview next
```

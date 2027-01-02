# Rice and fish in one field

A Telugu short follows two farmers pulling a rope across young rice. A small insect falls, a fish eats it and the camera travels back to the unplanted field. The viewer sees the refuge trench, raised bund, overflow pipe and mesh, then watches the fish gather when the field drains before harvest.

One narrator speaks to the viewer. The field workers act silently. The bottom caption follows a short Roman Telugu phrase with the current word in orange. The preview has no host characters, intro cards, music or audience quiz.

The scene uses a moving perspective camera, animated meshes, shadows, a transparent water section, underwater shading, weather and procedural crops. The fish and insect are enlarged in close views. The animation compresses the growing season. Trench size, stock density and pipe capacity are illustrative.

## Sources

- [FAO, Integrated agriculture-aquaculture, management of rice and fish](https://www.fao.org/4/y1187e/y1187e30.htm) describes the two-person rope method before the rice reaches the booting stage and discusses fish stocking after rice establishment.
- [FAO and WorldFish, Culture of Fish in Rice Fields](https://www.fao.org/4/a0823e/a0823e.pdf) covers dikes, screens, outlets and refuges in chapter 4.
- [FAO, refuge design](https://www.fao.org/4/y1187e/y1187e27.htm) explains why a low point collects water and fish.
- [FAO, Fish Culture in Rice Fields](https://www.fao.org/4/AC180E/AC180E07.htm) describes how trenches buffer extremes of water temperature.

## Test and render

Run from the repository root on Linux with Python 3.12, NumPy, SciPy, g++ and FFmpeg with libass and x264. Set FARM_FONTS to a directory containing Poppins Bold to match the mobile edit. DejaVu Sans Bold is the fallback. The preview never reads YouTube credentials or changes channel history.

```sh
(cd studio/paddy && bash compile.sh)
python3 studio/paddy/verify.py
```

Restore the approved narration in work/paddy/voice or run python3 studio/paddy/voiceover.py with the existing Google speech configuration. Listen to a new reading before release. The short sound repair in timing.py applies only to the original recording manifest.

For the local sound mix, work/paddy/sounds/farm.wav holds 30 seconds of outdoor birds, earth and water effects. rain.wav holds a 16-second shower. Both are original stereo PCM recordings generated at 48 kHz. The field edit uses these private assets locally. No audio or video from the four reference films is bundled. The render can use the clean narrator alone when the effects are absent.

```sh
python3 studio/paddy/timing.py
python3 studio/paddy/verify.py --timing
python3 studio/paddy/soundstage.py
FARM_WORKERS=4 python3 studio/paddy/picture.py
python3 studio/paddy/finish.py work/paddy/field.mp4
```

A push tagged [paddy] on the test branch checks every scene and moving parts. When the original narration artifact is available it also checks caption timings and renders several captioned frames. Full film assembly runs locally. There is no publish step.

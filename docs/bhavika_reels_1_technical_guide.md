# Bhavika (PeakX) reels: technical editing guide

How the client case study reels for Bhavika Agarwal (founder and head coach, PeakX) are built, end to end. It covers case study 1 (Priya, cabin crew) and case study 2 (Varuna, mother of three, UAE). Read this together with document 2, *Style and context brief*, which covers how the reels should look and feel.

The code lives in the GitHub repo `architsagarjain/smvideo`, branch `claude/wizardly-franklin-6xec2q`, folder `walking-reel/`. Everything below refers to paths inside that folder.

---

## 1. Tools and stack

| Job | Tool |
|---|---|
| Graphics, subtitles, animation | **Remotion 4.0.534** (React 19 + TypeScript 5.8). Each reel is one composition. |
| Video processing, HDR encode, audio | **ffmpeg** (libx265 10-bit HEVC, zscale, AAC) |
| HDR compositing | **Python 3** with **NumPy** and **OpenCV** (`cv2`). Custom scripts read frames as raw pixels and write them to ffmpeg. |
| Speech to text with word timings | **faster-whisper** (`scripts/transcribe.py`), CPU, int8, `word_timestamps=True`, English |
| Cutting her out of the background | **Robust Video Matting (RVM)**, `mobilenetv3` weights, run with PyTorch on CPU (`scripts/matte.py`) |
| Photo crops | Pillow (PIL) |
| Sound effects | A fixed pack of files in `sfx/pack/`, mixed by `scripts/series_audio.py` |
| Fonts | Local files in `public/fonts/`: Inter Tight (variable), Montserrat 900, Anton, Caveat |

Canvas: **1080 × 1920, 30 fps**, vertical. Final delivery: **HDR (HLG, BT.2020, 10-bit HEVC)**. The client asked for HDR only.

---

## 2. Folder layout (per reel)

```
footage/<reel>/raw/          her iPhone takes (.MOV, HLG) + client photos/videos  (git-ignored)
analysis/<reel>/             words.json, intervals.json, testimonial.json
public/<reel>/               SDR preview of her footage, cropped photos, clips    (git-ignored except emoji/)
src/<reel>/Reel.tsx          the Remotion composition (all graphics + subtitles)
src/<reel>/plan.json         timeline: subtitle chunks, event times, punch-in zooms
src/<reel>/timemap.json      how her voice maps to the output timeline (gap for the testimonial)
scripts/prep_<reel>.py       joins takes, cuts pauses, makes previews, crops photos
scripts/<reel>_plan.py       writes plan.json (subtitle chunks are written by hand here)
scripts/cues/<reel>.py       sound-effect cue list
scripts/<reel>_hdr.py        HDR compositor
scripts/<reel>_still.py      approval stills (SDR preview of a frame with all layers)
out/                         renders, layers, mixes                                (git-ignored)
../output/                   delivered videos
```

Case study 1 files: `prep_priya.py`, `priya_v2plan.py`, `src/priya/V2.tsx` (composition `PriyaV2`), `cues/priya2.py`, `priya_hdr2.py`, `priya_v2_still.py`.
Case study 2 files: `prep_varuna.py`, `varuna_plan.py`, `src/varuna/Reel.tsx` (composition `Varuna`), `cues/varuna.py`, `varuna_hdr.py`, `varuna_still.py`.

The easiest way to start a new case study is to copy the Varuna files and rename them. Varuna is the cleanest and most recent version.

---

## 3. Pipeline, step by step

### Step 1: Transcribe
Run `python3 scripts/transcribe.py <take.wav> <model> <take.json>` on each take (16 kHz mono wav pulled with ffmpeg). This gives word-level start and end times.

### Step 2: Join the takes and cut pauses (`prep_<reel>.py`)
- Join Bhavika's takes in script order.
- Cut every pause longer than **0.35 s**, keeping **0.10 s** either side of the speech. Start each take 0.08 s before the first word, and end it 0.22 s after the last word (0.7 s for the final take).
- **Snap every cut to whole frames.** Each kept piece's audio is cut to exactly `frames × 1600` samples (48 kHz ÷ 30 fps), with a 6 ms fade at each end.
  This is what keeps lip sync perfect. On case study 1 the audio drifted by up to 0.3 s by the end because the audio pieces were a few hundredths of a second shorter than the picture. Never cut audio and video separately by time.
- Writes:
  - `analysis/<reel>/intervals.json`: each kept piece as clip, first frame and frame count. The HDR compositor rebuilds her footage from this.
  - `analysis/<reel>/words.json`: word times on the joined timeline.
  - `public/<reel>/footage_1080.mp4`: an SDR preview of her footage, tone-mapped from HLG with `zscale … tonemap=hable`. Remotion and the matte use it; it is never delivered.
  - `footage/<reel>/source.wav`: her joined voice, frame-exact.
- Also prepares the client's testimonial cut (2–3 short moments of the call, each frame-snapped), any B-roll clips and cropped photos.
- Fix whisper mistakes in a `FIX` dictionary. For example, whisper heard "no, **he** wasn't on Ozempic" instead of "she".

### Step 3: Plan (`<reel>_plan.py` → `src/<reel>/plan.json`)
- **Subtitle chunks are written by hand** as a list of short beats, 2–6 words each, one idea per line, for example:
  `"her days started with [kids]"`, `"we built the plan *[around it]."`
  - `[ ]` marks the key word(s) that land big and green.
  - `*[ ]` puts the key word big **behind her head** (depth text).
  - The script checks every token against the transcript and asserts a match, so a typo fails loudly.
- Output time = source time until the testimonial point `S0`. After that, output time = source time + `G`, where `G` is the testimonial length. The client's call plays in that gap.
- Event times for each screen (hook, name tags, scenes, B-roll, before/after, testimonial, COACH, end card) are taken from word times. Screens always start on the word that triggers them.
- Punch-in zooms (`zoom` list): hard cuts that alternate scale 1.0 and 1.12 about the point (540, 900) every couple of lines. This replaces transitions.
- `END` (end card) = last word end + 0.35 s. The video runs 1.9 s past `END`.

### Step 4: Matte (cut-out of Bhavika)
`python3 scripts/matte.py <rvm_code_dir> <rvm_mobilenetv3.pth> public/<reel>/footage_1080.mp4 out/<reel>_alpha_720.mp4` runs RVM on her SDR preview and writes a grey alpha video, 720×1280, in the same frame order as her footage. It is used to:
- put the "behind" layer (big depth words, COACH) behind her head;
- draw the white outline around her while her name tag is up.

It takes about 1 hour on 4 CPU cores for 1,250 frames, so start it early. RVM source: github.com/PeterL1n/RobustVideoMatting (weights `rvm_mobilenetv3.pth`).

### Step 5: Build the composition (`src/<reel>/Reel.tsx`)
One component, rendered in **three transparent layers** chosen with the `layer` prop:

| Layer | Contents | Placed |
|---|---|---|
| `behind` | depth words, COACH | behind her (through the matte) |
| `front` | hook page, name tags, full-screen scenes, B-roll, photos, testimonial | over her footage |
| `top` | subtitles, end card | over everything |

`layer = 'all'` also draws an SDR preview of her footage, for checking in Remotion Studio.

Animation helpers live in `src/theme.ts` and `src/series/kit2.tsx`:
- `tween(t, start, dur, easing)`, `lerp(p, a, b)`;
- `EASE_OUT = bezier(0.16, 1, 0.3, 1)` for entrances, `EASE_IN = bezier(0.5, 0, 0.75, 0)` for exits, `EASE_IN_OUT = bezier(0.65, 0, 0.35, 1)`;
- `popAt(t, at)`, a spring (stiffness 210, damping 12) for pops.
All timing is in **output seconds** (`t = frame / 30`).

### Step 6: Approval stills (before any video render)
`PROPS='{"opt":"A"}' python3 scripts/<reel>_still.py <outdir> <scale> <frame> <frame> …`
- Renders the three layers for the chosen frames, with `scripts/stills.mjs` bundling once per layer.
- Composites them over her footage with the zoom and matte, so a still shows exactly what the frame will look like.
- Options are passed as props (`opt`, `food`, …), so all options live in one file.
- Join the stills into labelled contact sheets with PIL: an "as it starts" frame and a "finished" frame per option.
- **Send images, not videos.** The client asked for this to save usage.
- Afterwards, clean up with `rm -rf /tmp/remotion-webpack-bundle-*`. **Never** run that while a render is in progress.

### Step 7: Sound mix
```
OUT_FRAMES=<frames> TM_DIR=<reel> NO_MUSIC=1 python3 scripts/series_audio.py <reel> footage/<reel>/source.wav out/<reel>/mix.wav
```
- Places her voice segments by `src/<reel>/timemap.json`, leaving the testimonial gap silent.
- Adds the client's call audio from `INSERTS` in the cue file. It is level-matched to her voice and frame-exact with the video cuts.
- Adds sound effects from `cues(cue, rng)`. Cue times are source seconds; `at()` helpers in the cue file convert from output seconds. Times inside the testimonial gap use an offset from `S0`, and times after the last word use an offset from the last mapped time.
- Whooshes are lined up on their loudest point.
- Voice normalised to −18 dB RMS, then the whole mix to **−13.6 LUFS** integrated, with a limiter at 0.80. Output is 48 kHz, 24-bit.
- No music (`NO_MUSIC=1`). The client wants none unless she asks.

### Step 8: Render the layers
```
for L in behind front top; do
  npx remotion render src/index.ts <Comp> out/<reel>/$L.webm --props="{\"layer\":\"$L\"}" \
    --codec=vp9 --image-format=png --pixel-format=yuva420p --crf=18 --concurrency=3
done
```
These are VP9 with alpha. For about 55 s of video, the front layer takes about 5–15 min and the others 2–3 min.

### Step 9: HDR composite (`scripts/<reel>_hdr.py`)
```
GRADE_STOPS=0.33 GRADE2_STOPS=0.3 GRADE2_SAT=1.15 \
  python3 scripts/<reel>_hdr.py out/<reel> out/<reel>/mix.wav out/<reel>/final.mp4
```
For each output frame:
1. **Her footage** is decoded straight from the original iPhone HLG `.MOV`s using `intervals.json` (`-ss f0/30 -frames:v n`, scaled with `in_color_matrix=bt2020`) into float RGB. It stays in the HLG signal the whole way, so quality is never lost to SDR.
   During the testimonial gap, the last frame is held; the front layer covers it.
2. **Punch-in zoom**: `cv2.warpAffine` about (540, 900), using the same zoom list as Remotion.
3. **Behind layer**: blended in only where the matte says "not her": `base·m + over(base, behind)·(1−m)`.
4. **White outline** around her while her name tag is up: dilate the matte by 23 px, blur it a little, take the ring outside her, and paint it white.
5. **Front layer**: blended in with a per-window brightness lift (see below).
6. **Top layer**: blended in with the label lift.
7. **Grade**: convert to linear and multiply by `2^0.33`. Then a second pass multiplies by `2^0.3` and scales saturation ×1.15 around BT.2020 luma (0.2627, 0.678, 0.0593). This is the "bright + vivid" look (option 7).
8. Encode: ffmpeg `libx265 -preset medium -crf 16 -tag:v hvc1`, with `colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited`, `yuv420p10le`, AAC 320k and `+faststart`.

**How SDR graphics are converted to HLG.** Remotion graphics are SDR (sRGB). Converting them naively makes them look grey and dull next to her HDR footage, so each is converted like this:
```
linear = (rgb/255) ^ 2.4
lin2020 = linear @ M709→2020
hlg = HLG_OETF(lin2020 × 0.265 × boost)      # 0.265 = reference white
```
where `boost` is a pair `(gain, gamma)` chosen per moment:

| What | (gain, gamma) |
|---|---|
| Subtitles, name tags, outline, end card, dark scenes ("LIFT") | (2.2, 2.4) |
| Full-screen B-roll: gym clip, before/after photos, testimonial | (1.9, 2.15) |
| Dark full-screen graphic scenes | (2.0, 2.35) |
| Hook page and cut-out photos | (1.7, 2.4) |

Without the lift, white text looks grey against her bright white wall on an HDR phone.

### Step 10: Check before sending
- `ffprobe`: hevc, `color_transfer=arib-std-b67`, the right frame count, AAC present.
- Pull 12–18 frames across the reel, tone-mapped for viewing:
  `zscale=t=linear:npl=203,…,tonemap=hable`. Look at them as one contact sheet.
- Check for:
  - text over a face;
  - subtitles clashing with any element;
  - a subtitle repeating a word that a screen already shows;
  - lines carrying over into the next shot;
  - readability on her light top;
  - cropped faces;
  - layouts that aren't centred.
- Crop and zoom into the subtitle area at full size for readability.
- Copy to `../output/<name>_HDR.mp4`, commit and push. Files over 100 MB are not committed.

### Step 11: Fixes = splice, never a full re-render
The client's rule is: "Just splice, dont re render."
1. Work out the frame ranges that change, including the fade tail of any screen.
2. Render only those frames for all three layers:
   `--frames=a-b` → `out/<reel>_vN/<layer>_<a>.webm`.
3. Run the compositor in splice mode:
   ```
   GRADE… python3 scripts/<reel>_hdr.py <layer_dir> <mix.wav> <new.mp4> <previous_final.mp4> a-b,c-d
   ```
   Every frame outside the ranges is copied from the previous video; only the ranges are recomposited.
4. If only the sound changes, remix and mux it onto the existing video. Don't touch the picture.

---

## 4. Key components in `src/varuna/Reel.tsx` (reuse these)

| Component | What it does |
|---|---|
| `LpSubs` | Landing-style subtitles. Small white words blur in one by one; the key word lands big in green. Depth chunks put the key word behind her head. A line keeps the look of the screen it **started** on and fades out **with** that screen. `HIDE` drops a line whose words a screen already shows. |
| `Hook` | Dark top page (about 590 px). The headline builds word by word, client photos pop in, and a red strike can draw through a word. |
| `VarunaSticker` / `BhavikaTag` | Cut-out (or matte outline) with `NameBlock` (green) and `RoleBlock` (black) that wipe in, plus a curved `Connector` arrow from the tag to the person. |
| `Scene` | Full-screen dark scene: `#030806`, a moving green grid, a radial green glow, and a 1.05 → 1 scale-in. |
| `Big`, `Small`, `GreenPill`, `In3D`, `Person`, `RoundPic` | Kinetic type, pills, 3D swing-in, avatars and round photos, for the scenes. |
| `DayOpt` (A: 24-hour ring), `TodoOpt` (B: life orbit), `FoodNew` (2: giant type over her plate), `D15Opt` (A: day counter) | The chosen case study 2 scenes. |
| `GymClip` | Full-screen B-roll video with a slight 1.06 → 1 settle and a bottom gradient for the subtitles. |
| `BARoll` | Full-screen before photo, then a white flash and the full-screen after photo. "Before · Nov 1" / "After · Jan 14" pill at the top; dark gradient at the bottom for the subtitles. |
| `Testimonial` | The client's call over a blurred copy of itself, a "<Name>, in her own words" pill, and plain subtitles. |
| `BehindCoach` | "COACH" rises behind her head. |
| `EndCard` | A green slash sweeps across, then a black card with the PeakX logo and a "Comment “COACH”" button. |

---

## 5. Things that went wrong before (don't repeat)

| Problem | Cause | Fix now in the code |
|---|---|---|
| Lip sync drifted by up to 0.3 s by the end | Audio pieces cut by time, a little shorter than the frames | Cut by whole frames; samples = frames × 1600 |
| Lines repeated after a screen faded ("for her family", "7 kilos", "and her meetings") | The subtitle style was chosen per frame, so when the screen ended the same line was redrawn in the normal style | Style chosen by where the line starts; the line fades out with its screen |
| "2.5 kg" shown twice (pill plus subtitle) | The scene and the subtitle both said it | `HIDE` list for lines a screen already shows |
| Words hidden behind a photo | The photo layer was drawn over the subtitles | Subtitles are always in the top layer |
| Subtitles hard to read on her light top | The shadow was too soft | Inter Tight 700 with a stronger 3-part dark shadow |
| Green text unreadable on a yellow top | No contrast under it | Dark bottom gradient on full-screen photos; subtitles lower down |
| White graphics looked grey in HDR | Plain SDR → HLG conversion | The brightness lifts in the table above |
| A render died when the container restarted | Long renders run in the background | Check the logs when you resume; restart only the missing layers |
| A render broke after its bundle was deleted | `rm -rf /tmp/remotion-webpack-bundle-*` ran during a render | Only clean bundles when nothing is rendering |

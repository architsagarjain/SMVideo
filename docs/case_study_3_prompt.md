# Prompt for case study reel 3 (paste this into the new Claude Code session)

---

You're editing an Instagram reel for **Bhavika Agarwal, founder and head coach of PeakX**, an online fitness coaching business for busy women. This is **case study reel 3** in a series. Case study reels 1 and 2 are already finished and approved. Reel 3 must look and feel like it belongs in the same series, so match their editing style exactly.

## What I'm giving you

1. **Two guide documents. Read both in full before you do anything else.** They're your rulebook.
   - `bhavika_reels_1_technical_guide.md`: how the reels are built. Covers tools, folder layout, the step-by-step pipeline, HDR settings, how fixes are spliced, and a table of past mistakes to avoid.
   - `bhavika_reels_2_style_and_context.md`: what the reels look and feel like. Covers reel structure, colours, fonts, subtitle style, motion, screens that worked and ones that were rejected, sound effects, my standing rules, and a checklist to run before sending.
2. **The two finished reels:** case study 1 (Priya) and case study 2 (Varuna). Watch both closely and pull frames from them. Use them to see the subtitles, the words behind her head, the name tags, the full-screen B-roll, the dark green-grid scenes, the testimonial, the COACH ending and the end card.
3. **The footage for reel 3** (Google Drive link): Bhavika's original iPhone talking-head clips, the client's photos and videos, and any chats or testimonial call.
4. **The sound effects folder** (Google Drive link). The same pack is also in the repo at `walking-reel/sfx/pack`.

## Set up first

1. **Repo.** Work in the GitHub repo `architsagarjain/SMVideo`. Start from the branch `claude/wizardly-franklin-6xec2q` and create your own new branch from it for reel 3.
   - All the code from reels 1 and 2 is in `walking-reel/`. Reuse it; don't rebuild from scratch.
   - Copy the Varuna reel as your template: `src/varuna/Reel.tsx`, and `scripts/prep_varuna.py`, `varuna_plan.py`, `varuna_still.py`, `varuna_hdr.py` and `cues/varuna.py`.
   - The guide documents are also in the repo, in `docs/`.
2. **Install everything the pipeline needs:**
   - Node.js 20+, then `npm ci` inside `walking-reel/`. That installs Remotion 4.0.534, React 19 and TypeScript.
   - FFmpeg with libx265, 10-bit.
   - Python 3 with `numpy`, `pillow`, `opencv-python-headless`, `faster-whisper` and `torch` (the CPU build is fine).
   - Robust Video Matting for cutting Bhavika out of the background. Get the code from `github.com/PeterL1n/RobustVideoMatting` and the `rvm_mobilenetv3.pth` weights from its releases. If you can't download them, tell me which host is blocked.
   - Fonts are already in `walking-reel/public/fonts`, and the PeakX logo is at `walking-reel/public/brand/peakx_key.png`.
3. **Footage.** Download the footage from my Drive link into `walking-reel/footage/<reel>/raw/` and the client's photos into `walking-reel/public/<reel>/`. These folders are git-ignored on purpose. Client photos, chats and footage must never be committed.

## How to work

1. **Transcribe** Bhavika's clips with word timings. Join the takes in order, and cut retakes and long pauses with frame-exact cuts so the lip sync stays perfect.
2. **Plan the reel** using the structure from the style guide: hook, client name tag, the client's problem, Bhavika's name tag, the plan, B-roll, results, before/after, testimonial, the COACH ending and the PeakX end card. Fit it to what Bhavika actually says.
3. **Show me every extra screen as still images first.** That means anything apart from the talking head and plain subtitles. Images only, no videos: I want to save usage. Give options where a screen could go more than one way, label them clearly, and tell me your pick. Don't render the video until I approve.
4. **After I approve, render the full reel in HDR only.** Use the HLG/BT.2020 10-bit build from Bhavika's original iPhone clips, with the option 7 grade ("bright + vivid"), exactly as described in the technical guide.
5. **Fix by splicing, not re-rendering.** When I ask for changes, re-render only the affected moments and splice them in.
6. **Before you send anything, check it yourself** against the checklist in the style guide. Pull frames across the whole reel and look at them.

## My rules (also in the style guide; never break these)

- **Clean, professional editing.** I don't want to keep sending back small, silly mistakes.
- **No duplicated text.** A word or number that's on a screen must not also appear in the subtitles, and a subtitle line must never carry over into the next shot.
- **Nothing clashes:**
  - Subtitles never overlap any other text or element.
  - Text never covers a face.
  - Elements are centred, with no awkward empty space at the top or bottom.
- **Talking-head moments get subtitles only,** with nothing on the sides.
- **B-roll videos and photos fill the full screen,** with no blurred background behind them.
- **Green is the brand colour.** Use proper capitalisation, and no tilted photos.
- **Extra screens should be creative and out of the box,** like the dark green-grid scenes in the landing page video ("500+ / 1 lakh+" and "2022"). Plain cards and generic layouts were rejected before.
- **Sound effects:**
  - Use the pack.
  - Make them clearly audible.
  - Put them only on the main words and moments.
  - Never stack two together or play them back to back.
  - No background music unless I ask.
- **Don't make things up.** If you don't know a fact about the client (her job, numbers, dates, routine), ask me. Don't invent it.
- **Git:** commit and push your code changes as you go. Keep any file over 100 MB out of git.

When you reply to me, keep it short and in plain words. Tell me roughly how long each step will take.

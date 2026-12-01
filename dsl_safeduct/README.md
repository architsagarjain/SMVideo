# DSL Safeduct – outdoor gantry cranes (1:1 post video)

`output/dsl_safeduct_1080x1080.mp4` — 1080×1080, 30 fps, 29.4 s, H.264 + AAC, −16 LUFS.

Built with Remotion (`src/DslSafeduct.tsx`) on the layout of the reference post (`reference/reference_post.webp`).

## Edit
- 7 shots from the 2-min raw site clip (raw seconds): 0.5–4.5, 30–34, 40–44.5, 57.5–62.5, 63–67.5, 88–92, 108–112.
  Skipped: a head blocking the lens, sun-glare silhouettes, tilted ground shots.
- Each shot is stabilised (vidstab), lightly denoised and graded, and cropped to the frame's 1.61:1 window (`tools/prep_clips.sh`).
- Original audio (incidental chatter) replaced by an original synthesized music bed (`tools/music.py`) — no licensing needed.

## Motion graphics (minimal)
- Logo drops in, frame scales up softly, title lines rise out of a mask, description and footer slide in (first ~1.5 s).
- 12-frame crossfades, slow 4.5 % push-in per shot, thin orange progress line under the footage.
- Shot labels (bottom-left of the frame) — edit the `SHOTS` list in `src/DslSafeduct.tsx`.
- End card: logo + website inside the frame.

The logo, title, description and footer are the exact pixels from the reference post (`tools/extract_assets.py`), not retyped.
Labels and end-card URL use Poppins (SIL OFL, `public/fonts/Poppins-OFL.txt`).

## Rebuild
`./build.sh` (or `./build.sh /path/to/raw.mp4` to re-cut the shots). Preview/tweak live with `npm run studio`.

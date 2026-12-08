# Reel 10 in 3D (three.js, anidoodle three-core)

The same voice, cues, captions, music mix and end cut as the flat version, with the pictures rebuilt as toy-diorama sets in three.js.

To rebuild (after the flat version's steps 1–3 in `../anim/README.md`):
1. Copy `ib3d.ts` into `art/src/three-core/`, `dadaji3d.ts` and `../anim/ibKit.ts` and `../anim/dadajiData.json` into `art/src/canvas-core/`, and `page-dadaji3d.ts` into `art/src/hosts/`.
2. `node tools/render.mjs dadaji3d --workers 4 --out out/dadaji3d.mp4` (1182 frames, silent; about 1 s a frame on CPU WebGL).
3. Concatenate with `../output/finale.mp4` and lay `../audio/mix/dadaji_mix.wav` under it (two-pass x264 8 Mbps, AAC 320k).

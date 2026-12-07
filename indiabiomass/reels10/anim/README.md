# Reel 10 animation sources (anidoodle engine, flat-vector style)

Drawn in code with the anidoodle skill's engine. To rebuild:
1. `node <anidoodle>/engine/tools/scaffold.mjs ./art --film trial --format 9x16 --duration 10 && cd art && npm install --omit=optional`
2. Copy `ibKit.ts`, `reel10.ts`, `dadajiData.json` into `art/src/canvas-core/`, `page-reel10.ts` into `art/src/hosts/`,
   and `film/public/fonts/Archivo.ttf` into `art/assets/fonts/`.
3. Engine patch (font imports in hashing): in `tools/build-page.mjs` bakeHashes, read `resolve(p.replace(/^[a-z-]+:/, ""))`.
4. `node tools/render.mjs reel10 --workers 4 --out out/reel10.mp4` (1182 frames, silent).
5. End cut: `npx remotion render R10Finale ../reels10/output/finale.mp4 --crf=12` in film/.
6. `python3 ../reels10/mix.py`, then concat picture + finale with `audio/mix/dadaji_mix.wav` (two-pass x264 8 Mbps, AAC 320k).

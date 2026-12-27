# Year wrapped 2026

Year-end reel for Shaadi Mangalam, 1080x1920, 30 fps, about 89 s, cut to a 110 BPM song.

- `data.json`: the 2026 figures from Shaadi Mangalam's team.
- `reel.html`: every scene; `draw(t)` renders any moment.
- `prep_assets.py`: cuts the ChatGPT image grids into portraits, wedding and family tiles.
- `make_audio.py`: cuts the tracks in `music/` (made with ElevenLabs Music) to the reel; A, B and C are the candidates.
- `shoot.js`: `node shoot.js stills OUTDIR t1,t2` or `node shoot.js video OUT.mp4 START END`.
- `options.js`, `options_shoot.js`: cover, kundli and end slide options.
- `preview/`: stills, option boards and music previews sent for approval.

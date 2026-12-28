# Year wrapped 2026

Year-end reel for Shaadi Mangalam, 1080x1920, 30 fps, about 89 s, cut to a 110 BPM song.

- `data.json`: the 2026 figures from Shaadi Mangalam's team.
- `reel.html`: every scene; `draw(t)` renders any moment.
- `prep_assets.py`: cuts the ChatGPT image grids into portraits, wedding and family tiles.
- `make_audio.py`: fits the songs in `music/` (original songs made with ElevenLabs Music) to the reel: `python3 make_audio.py 1|2|3 OUT.wav`.
- `shoot.js`: `node shoot.js stills OUTDIR t1,t2` or `node shoot.js video OUT.mp4 START END`.
- `options.js`, `options_shoot.js`, `options_board.sh`: photographic scene options for the cover and kundli slides (`assets/sc_*.jpg`), and the labelled boards.
- Final choices: cover 4 (diyas), kundli 2 (tied scrolls, layers from `prep_layers.py`), end slide 1, instrumental 1 (`music/inst1_melodic_house.mp3`), logo `assets/logo_full.png`.
- `preview/`: stills, option boards and music previews sent for approval.

# Christmas reel

The original video (0–55.15 s) with the new animated end screen (8 s, 0.6 s dissolve), with the original audio replaced by
"Christmas Emotional Piano" (SoundRiver, archive.org jamendo-356971) starting at 0:02.7. That offset lines the music's
swell (song 58.5 s) up with the end-screen logo reveal and puts musical accents on the story's scene cuts.

- `FACE=gelasio python3 animate_end2.py assets/end_screen_clean.png end.mp4` renders the end screen (v2): the text-free plate with the
  headline (Gelasio, matched to the original design's size and placement) and heart divider typeset and revealed with soft wipes.
  `animate_end.py` was v1, which lifted text off the flat image.
- Assembly: ffmpeg xfade of source (trimmed to 55.15 s) and end.mp4 at offset 54.55, then the music at -14 LUFS.

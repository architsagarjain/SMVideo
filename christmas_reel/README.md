# Christmas reel

The original video (0–55.15 s) with the new animated end screen (8 s, 0.6 s dissolve), with the original audio replaced by
"Christmas Emotional Piano" (SoundRiver, archive.org jamendo-356971) starting at 0:02.7. That offset lines the music's
swell (song 58.5 s) up with the end-screen logo reveal and puts musical accents on the story's scene cuts.

- `animate_end.py assets/end_screen.png end.mp4` renders the end screen.
- Assembly: ffmpeg xfade of source (trimmed to 55.15 s) and end.mp4 at offset 54.55, then the music at -14 LUFS.

# Bhavika (PeakX) reels: style and context brief

Give this to any Claude session that edits a reel for Bhavika, together with document 1, *Technical editing guide*. Following both should give the same look, feel and quality as case study 1 (Priya) and case study 2 (Varuna).

---

## 1. Who and what

- **Bhavika Agarwal** is the founder and head coach of **PeakX**, an online fitness and fat-loss coaching business for women. Clients are mostly busy women: working professionals, mothers, people who travel.
- **Case study reels** are Instagram reels (about 55–90 s, 9:16) in which Bhavika talks to camera about one client. They cover the client's situation, how the plan fit her life, the results, and the client's own words. They end with "comment COACH". They get pinned on her profile, so they must look premium and professionally edited.
- **Tone:** warm, confident and real. No hype graphics, no stock-looking templates, no clutter.
- **Brand colour:** PeakX **green**. Green is used where a reference reel uses another colour, for example blue.

---

## 2. Reel structure (case study template)

| # | Section | Typical length | What's on screen |
|---|---|---|---|
| 1 | **Hook** | 0–3 s | Dark page across the top third. The headline builds word by word ("That's Varuna, and no, she wasn't on Ozempic."). Before and after photos pop in on the page; a red strike can hit the punchline word. The page slides off her. |
| 2 | **Who the client is** | 3–7 s | Client cut-out with a white outline, green name block and black role block(s) ("Mother of 3", "Business owner, UAE"), and a curved arrow from the tag to her. |
| 3 | **Her problem / her life** | 7–13 s | Full-screen dark graphic scenes that show her situation (24-hour ring, her life orbiting her). |
| 4 | **Bhavika introduces herself** | ~2 s | White outline around Bhavika, a green "Bhavika" block, a black "Founder, PeakX" block, and an arrow from the tag to her head. |
| 5 | **How the plan fit** | 13–25 s | Key words go big behind Bhavika's head ("around it"). Full-screen B-roll: her food (plate full screen with HOME / COOKED), gym video full screen. |
| 6 | **Early result** | 3–4 s | Day counter scene ("Day 1 → 15", "−2.5 kg" pill). |
| 7 | **Big result** | 3–4 s | Before photo full screen, white flash, after photo full screen. Tags "Before · Nov 1" / "After · Jan 14". The number ("7 kilos") lands in green. |
| 8 | **Proof line** | 1–2 s | Depth word behind her head ("injections"). |
| 9 | **Testimonial** | 8–12 s | The client's video call (2–3 short cuts), a "<Name>, in her own words" pill, and plain subtitles. |
| 10 | **CTA** | 4–6 s | "natural" behind her head, then "COACH" rises huge behind her as she says it. |
| 11 | **End card** | ~2 s | A green slash wipes across into black, the PeakX logo, and a "Comment “COACH”" button. |

Case study 1 (Priya, cabin crew, 72→66 kg, waist 34→28 in) followed the same arc:
- **Hook:** "How did a cabin crew member with no kitchen…" with her crew photo and a hotel photo.
- **Travel:** a photo carousel above Bhavika's head for flights and layovers.
- **Priya's cut-out** with a name tag.
- **Depth words:** "hotel", "any country" and "any airport" go big behind Bhavika's head, one by one.
- **Chats:** WhatsApp chat screenshots placed fully above Bhavika's head.
- **Gym clip.**
- **Before/after** with numbers under the photos ("72 kg → 66 kg", "34 in → 28 in").
- **Message feed:** client messages scroll in one centred column, with no subtitles over it.
- **Testimonial**, then **COACH**, then the **end card**.

---

## 3. Visual language

### Colours
| Use | Value |
|---|---|
| Name blocks, COACH, end-card button | `#14B83A` (saturated PeakX green that holds up on her light wall) |
| Green type gradient (key words, big scene type) | `#B8FFCB → #4BE77A → #13B13E`, top to bottom |
| Scene greens | `#3BE06A` (G1), `#13B13E` (G2) |
| Dark scene background | `#030806`, with grid lines `rgba(59,224,106,0.09)` every 96 px, slowly moving, and a soft radial green glow |
| Text | white `#FFFFFF`; ink `#121212` |
| Warnings / strike | red `#FF4B4B` / `#E5484D` |
| Brand reference | `#4CC75A` (the green of the PeakX "X") |

### Fonts
- **Inter Tight** 600–800: small subtitle words, pills, name and role blocks.
- **Montserrat 900**: big green key words and big scene type, with tight letter spacing (about −3.5%).
- **Anton**: "COACH" behind her (330 px, 16 px black outline) and outline type such as "90 DAYS".
- **Caveat** (handwriting) was tried for name tags; the client didn't like it. Use clean blocks instead.

### Subtitles (the most important part)
- **Style:** small white words (Inter Tight 700, 44–50 px) blur up one by one as she says them. Each takes 0.3 s: opacity, 12 px rise and 8 px blur.
- **Key word:** one per line lands big (Montserrat 900, green gradient, up to about 112 px) with a soft green glow. Words before it spread across its width above; words after it sit under it on the right. A single word after it is centred under it, for example "life / away".
- **Behind her head:** about once every 9 seconds, a key phrase goes big (up to 210 px) across the top, about y 500, with her head in front of it. Words after it sit in front of her on her chest so none get hidden, for example "hotel" then "any country".
- **Position:** on her chest at about y 1290. On full-screen dark scenes, a plain white line at about y 1530. On the gym B-roll, y 1600. On full-screen photos, y 1620 over a dark gradient.
- **On full-screen screens, subtitles are plain:** no big green key word, because the screen already carries the big type.
- **Never** show the same words twice. If a screen shows "−2.5 kg", hide the "2.5 kilos" subtitle.
- **A line leaves with its screen.** It never carries into the next shot or reappears in a different style.
- **Readability first:** a strong dark text shadow, plus a dark gradient or pill on busy or bright backgrounds. Bright green on a yellow top needs a dark base under it.
- **Words:** proper capitalisation, written by hand in short beats, one idea per line. Fix whisper mistakes.
- **No subtitles** during: the hook (the page carries the words), the message feed, the ₹99-type price screens, the moment COACH rises, and the end card.

### Motion
- **Entrances:** ease-out `bezier(0.16, 1, 0.3, 1)`, about 0.3–0.5 s. Exits: ease-in, 0.25–0.3 s. Pops: springy.
- **Pace:** no transitions or flares. Every couple of lines, hard-cut between a normal and a 1.12× tighter framing.
- **Full-screen screens:** a quick fade in (about 0.2 s) and a slight scale settle (1.05 → 1, or 1.06 → 1 on B-roll). Photos get a slow Ken Burns zoom.
- **3D:** props swing in from the side with depth and blur, then float gently, like the landing video's "500+ / 1 lakh+" network and "2022" photo tunnel.
- **No tilted photos.** Keep elements **centred** with no awkward empty space at the top or bottom.

### Full-screen scenes (the "out of the box" standard)
The client judges every extra screen against the landing video's best moments:
- **"500+ women / 1 lakh+ community":** a globe and network of people connected by lines, building around Bhavika.
- **"2022 I started documenting my journey":** her photos flying out of depth.

Generic cards, plain lists, callout lines, spinning text rings, polaroids, sliders and stat cards were all rejected as "very bad / not cool enough". What worked:
- **24-hour ring:** a glowing donut; the amber "Kids" arc fills, then the green "Work" arc closes the day, with the big word in the centre.
- **Life orbit:** her photo in the centre, task pills linked by green lines, and "Her health" greyed out, drifting off on the outer ring.
- **Day counter:** a huge green number rolling from 1 to 15, her two photos swinging in, then a "−2.5 kg" pill.
- **Home-cooked:** her plate full screen with a slow zoom. A huge green "HOME" and "COOKED", **the same size**, stacked and centred, with a soft dark glow behind.
- **Before/after:** **plain full-screen photos, like B-roll**, one after the other. The client called the graph, flip-card and slider versions "trash".

### Colour grade
- **Final grade on both case studies:** brightness +0.33 stop (option 2), then "bright + vivid" (option 7): +0.3 stop and saturation ×1.15.
- **No beauty filters,** no skin smoothing, no tint, no contrast "look". It should still look natural.
- B-roll and photos are lifted so they don't look dull next to her footage.
- Before/after photos and message screenshots must not look dark. The client flagged them as dull once.

---

## 4. Sound

- **Few, audible effects, only on main moments.** The client said one on every word was "way too much".
- **Never two effects back to back** (closer than about 0.4 s). One effect per moment, not layered stacks.
- **No background music** unless asked.
- **Typical cue sheet** (case study 2, 25 cues in 55 s):

| Moment | Sound (`sfx/pack/`) | Gain dB |
|---|---|---|
| Hook page slams in | `x_boom` | −17 |
| Photo pops | `y_shutter` | −17 |
| Red strike on the punchline | `x_clickhit` | −14 |
| Name tag | `x_paper` | −18 |
| Full-screen scene or B-roll comes in | `whoosh_fast` | −16 |
| Change inside a scene | `y_swoosh` / `x_blip` | −16 to −18 |
| Word goes big behind her head | `whoosh_soft` | −15 |
| Key number (−2.5 kg) | `x_clickhit` | −14 |
| Before photo | `whoosh_deep` | −16 |
| Cut to the after photo | `x_whip` | −15 |
| Final number (7 kilos) | `y_ding` | −17 |
| Into / out of the testimonial | `whoosh_deep` / `x_whip` | −17 |
| Build to COACH, COACH rises | `y_riser`, then `x_boom` | −19 / −16 |
| End-card slash, logo lands | `whoosh_cine`, then `x_deep` (a soft low swell) | −13 / −20 |

- The client found the old end-screen ding "very bad". Use a subtle swell.
- **Mix:** her voice is the star. The client's call is matched to her level. Loudness is about −14 LUFS.

---

## 5. How to work with the client (workflow rules)

1. **Read the script and the reference** she shares. Match her script order exactly.
2. **Options as images only.** For every new screen, send 2–5 options as labelled stills: "as it starts" and "finished" side by side. Number them so she can reply "3A, 4B". Don't make option videos; she wants to save usage.
3. **Give a recommendation** with every option set.
4. **After she picks, render the full reel in HDR.** HDR only; she said the SDR previews look low quality.
5. **Fixes = splice only.** Re-render just the changed moments and copy everything else from the last version. Never re-render the whole video for a fix.
6. **Check it yourself before sending** (contact sheet of frames, full-size crops of subtitles). She explicitly asked for clean editing without "silly mistakes" she has to send back. The usual mistakes were: duplicated words, subtitles carried into the next shot, text over faces, elements clashing, off-centre layouts, unreadable text.
7. **Keep her posted with a time estimate** when a render is long, and send the file as soon as it's done.
8. **Keep client photos, chats and footage out of git.** Commit the code and push it.
9. **Write proper capitalisation** everywhere.

### Her standing preferences (collected)
- Text never covers a face. Subtitles never clash with any other element.
- During the talking head, only subtitles, nothing on the sides. Name tags, depth words, chats placed above her head and similar moments are the exceptions.
- No tilted photos. Centre everything. Avoid empty space at the top or bottom of a screen.
- B-roll videos fill the whole screen, with no blurred background behind them.
- Name tags: clean green and black blocks (option "A"), with arrows going from the tag to the person, not overlapping the text. A plain white outline around the person, not a black glow.
- Words on a screen are never repeated by the subtitle.
- Make it feel like the reference: hooked from the first second, fast but clean.
- Green, not any other accent colour.
- Start the reel the instant she starts speaking. Trim any silence at the head.

---

## 6. References and sources

- **Editing-style references:**
  - A fast "Moxie"-style talking-head reel (shared via Drive) for word-by-word subtitles, words behind the head and photos popping in.
  - The landing-page reference reel (shared in the PeakX landing-page Drive folder) for the dark grid screens and 3D motion, which used blue; PeakX uses green.
- **Bhavika's own videos as style anchors:**
  - The PeakX landing-page video, especially "500+ / 1 lakh+" and "2022".
  - Case study 1 (`output/bhavika_priya_case_study_reel_v7_HDR.mp4`, the latest version) and case study 2 (`output/bhavika_varuna_case_study_reel_v2_HDR.mp4`).
- **Client material** comes from the Drive folders the client shares: Bhavika's iPhone takes (HLG .MOV), the client's before/after and check-in photos, plate photos, gym videos, WhatsApp screenshots, and the recorded testimonial call.
- **PeakX logo:** `public/brand/peakx_key.png` (in git; Priya reel uses a copy in `public/priya/`) (lifted from an earlier PeakX end card).
- **Stock photos used** (free Pexels licence, credit kept on file) in the case study 1 travel carousel:
  - [Airplane wing from window](https://www.pexels.com/photo/clouds-and-airplane-wing-from-plane-window-3770090/)
  - [City view from hotel room](https://www.pexels.com/photo/city-skyline-view-from-modern-hotel-room-34146887/)
  - [Airport departures board](https://www.pexels.com/photo/airport-departures-board-12940608/)
  - [Plane cabin interior](https://www.pexels.com/photo/interior-of-airplane-with-passengers-1547739/)
  - [Hotel room](https://www.pexels.com/photo/bed-in-a-hotel-room-19988067/)
  Prefer the client's own photos when she has them.
- **Emoji / 3D icons:** Apple-style emoji PNGs in `public/varuna/emoji/` (child, woman with laptop, sunrise, moon and similar).
- **Sound effects:** the user's own pack in `sfx/pack/`.
- **Tools and models:** Remotion, ffmpeg/x265, faster-whisper, Robust Video Matting (PeterL1n), Python with NumPy, OpenCV and Pillow.

---

## 7. Quick checklist before sending any reel

- [ ] Starts on her first word, with no silence.
- [ ] Every subtitle line appears once, in one place, and leaves with its screen.
- [ ] No text on any face; nothing clashes.
- [ ] Subtitles readable everywhere (her light top, photos, yellow clothing).
- [ ] Full-screen B-roll fills the frame; photos aren't dull.
- [ ] Every scene centred, with no odd empty space.
- [ ] About 20–25 sound effects at most, none back to back, no music.
- [ ] Lip sync is right at the start, middle and end.
- [ ] HDR: hevc, HLG (`arib-std-b67`), BT.2020, 10-bit, AAC.
- [ ] Grade: +0.33 stop, then +0.3 stop and saturation ×1.15. No other filters.
- [ ] Committed and pushed; the video is in `output/`.

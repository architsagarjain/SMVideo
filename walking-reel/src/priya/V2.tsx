import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {EASE_IN, EASE_OUT, lerp, tween} from '../theme';
import {ANTON, popAt} from '../series/kit2';
import {BRAND, GROT} from '../ads/extras';
import {BA, BeforeAfter, BehindCoach, CAPS, CHATS, COACH, Chat, FPS, G, Gym, Numbers, O, S0, TEST, Testimonial, WALL, WORDS, WallFeed, clamp} from './Reel';
import plan from './v2plan.json';

/**
 * Priya case study, v2 (after the Moxie reference): word-by-word subtitles stacked beside her head (partly
 * behind her hair), a hook "page" with photos popping in, a photo carousel above her head, cut-out stickers with
 * handwritten labels, hard-cut punch-ins instead of flares, and a PeakX end card. Rendered as layers for the HDR
 * export (scripts/priya_hdr2.py); `layer="all"` is a quick SDR preview without the matte effects.
 */
const TIGHT = 'Inter Tight';
const HAND = 'Caveat';
loadFont({family: TIGHT, url: staticFile('fonts/InterTight.ttf'), weight: '100 900'});
loadFont({family: HAND, url: staticFile('fonts/Caveat.ttf'), weight: '400 700'});
const MONT = 'Montserrat';
loadFont({family: MONT, url: staticFile('fonts/montserrat-latin-900-normal.woff2'), weight: '900'});

const W = '#FFFFFF';
const INK = '#121212';
const GREEN = BRAND; // PeakX green
const GREEN_INK = '#178A33';
const COACH_GREEN = '#14B83A'; // saturated PeakX green that holds up against her light wall
export const V2_END = 85.42; // end card starts (output s)
export const V2_FRAMES = Math.round((V2_END + 1.9) * FPS);

export type V2Opts = {
  subMode?: 'side' | 'ink' | 'centre' | 'lp';
  hookMode?: 'page' | 'dark' | 'none';
  photoMode?: 'carousel' | 'pop';
  stickerMode?: 'cutout' | 'card';
  endMode?: 'button' | 'tagline';
  tagMode?: 'hand' | 'blocks' | 'pill' | 'bar';
  layer?: 'all' | 'front' | 'behind' | 'top';
};

// ------------------------------------------------------------------------------------------------
// Timeline
// ------------------------------------------------------------------------------------------------
const HOOK_END = 2.95; // the page holds "How did a cabin crew member with no kitchen,"
const CAR = {a: 10.5, b: 18.69};
const CARDS = [
  {src: 'priya/stock/plane.jpg', at: 10.57},
  {src: 'priya/stock/city.jpg', at: 12.74},
  {src: 'priya/stock/departures.jpg', at: 14.66},
  {src: 'priya/stock/cabin.jpg', at: 16.11},
];
const PRIYA = {a: 18.77, b: 21.35};
const BHAV = {a: 27.21, b: 29.6}; // outline drawn by the HDR compositor from the matte
const QATAR_NONE = {a: 1.0, b: 2.95}; // hook "none": Qatar card above her head
// windows where subtitles go bottom-centre on top (full-screen or busy graphics)
const OVERLAYS = [
  {a: O(37.91) - 0.05, b: O(41.6) + 0.3}, // gym clip
  {a: BA.a - 0.05, b: BA.b + 0.4}, // before / after
  {a: TEST.a - 0.05, b: TEST.b + 0.05}, // testimonial
];
const inWin = (t: number, w: {a: number; b: number}) => t >= w.a && t < w.b;

// zoom plan: hard-cut punch-ins per subtitle chunk (shared with the HDR compositor)
type Z = {a: number; b: number; s: number};
const ZPLAN = (plan as {zoom: Z[]}).zoom;
export const zoom2 = (t: number) => ZPLAN.find((z) => t >= z.a && t < z.b)?.s ?? 1;
export const ZOOM_ORIGIN = {x: 540, y: 900};

// ------------------------------------------------------------------------------------------------
// Word-by-word subtitle chunks
// ------------------------------------------------------------------------------------------------
const KEYW = ['kitchen', 'routine', 'flights', 'waist', 'layovers', 'meal', 'hotel', 'country', 'airport', 'gym', 'sugar', 'full', 'abs', 'mirror', 'coach', 'craved', 'sweet', 'restricting', 'impossible'];
const UNITS = ['inches', 'days', 'years', 'kilos', 'weeks'];
type Chunk = {text: string; s: number; e: number; toks: string[]; times: number[]; keys: boolean[]; side: 'L' | 'R'; test: boolean};
const bare = (x: string) => x.replace(/[^\w]/g, '').toLowerCase();
const isNum = (x: string) => /^\d/.test(bare(x)) || ['two', 'six', 'ten'].includes(bare(x));
// re-split a few lines so a phrase lands as one beat: "90 days" on its own line (both times), and
// "hotel" / "any country" as two lines so each word can go big behind her head
const REGROUP: {from: number; to: number; groups: number[]}[] = [
  {from: 4, to: 5, groups: [5, 2, 3]}, // of her waist in just | 90 days? | Despite long flights,
  {from: 21, to: 21, groups: [1, 2]}, // hotel, | any country,
  {from: 39, to: 40, groups: [5, 2, 5]}, // And here we are in | 90 days, | 72 kilos down to 66,
  {from: 41, to: 42, groups: [4, 3, 4]}, // waist from 34 inches | to 28 inches. | And the best part,
];
type Cap0 = {text: string; s: number; e: number};
const CAPS2: Cap0[] = (() => {
  const out: Cap0[] = [];
  for (let i = 0; i < CAPS.length; i++) {
    const r = REGROUP.find((x) => x.from === i);
    if (!r) {
      out.push(CAPS[i]);
      continue;
    }
    const span = CAPS.slice(r.from, r.to + 1);
    const toks = span.flatMap((c) => c.text.split(' '));
    const s0 = span[0].s, e0 = span[span.length - 1].e;
    const ws = WORDS.filter((w) => O(w.s) >= s0 - 0.12 && O(w.s) < e0 - 0.02);
    const tt = toks.map((_, j) => (ws.length === toks.length ? O(ws[j].s) : s0 + ((e0 - s0) * j) / toks.length));
    let j = 0;
    r.groups.forEach((n, g) => {
      const s1 = g === 0 ? s0 : tt[j] - 0.03;
      const e1 = g === r.groups.length - 1 ? e0 : tt[j + n] - 0.03;
      out.push({text: toks.slice(j, j + n).join(' '), s: s1, e: e1});
      j += n;
    });
    i = r.to;
  }
  return out;
})();
// these always go big behind her head, one after another
const FORCE_DEPTH = ['hotel,', 'any country,', 'any airport.'];
export const CHUNKS: Chunk[] = (() => {
  let k = 0;
  return CAPS2.map((c) => {
    const toks = c.text.split(' ');
    const test = c.s >= TEST.a - 0.05 && c.s < TEST.b;
    const ws = test ? [] : WORDS.filter((w) => O(w.s) >= c.s - 0.12 && O(w.s) < c.e - 0.02);
    const times = toks.map((_, i) => (ws.length === toks.length ? O(ws[i].s) : c.s + ((c.e - c.s) * i) / toks.length));
    const keys = toks.map((tk, i) => KEYW.includes(bare(tk)) || isNum(tk) || (UNITS.includes(bare(tk)) && i > 0 && isNum(toks[i - 1])));
    const forced = (plan as {side: Record<string, 'L' | 'R'>}).side[c.s.toFixed(2)];
    const side = forced ?? (k++ % 2 === 0 ? 'L' : 'R');
    return {text: c.text, s: c.s, e: c.e, toks, times, keys, side, test};
  });
})();
const chunkAt = (t: number) => {
  let i = -1;
  CHUNKS.forEach((c, j) => {
    if (c.times[0] - 0.03 <= t) i = j;
  });
  if (i < 0) return null;
  const c = CHUNKS[i];
  const n = CHUNKS[i + 1];
  if (t > c.e + 0.5 && (!n || t < n.times[0] - 0.03)) return null;
  if (n && t >= n.times[0] - 0.03) return null;
  return c;
};
/** Greedy line breaks: short lines, like the reference (1-2 words). */
const lines = (toks: string[], max: number) => {
  const out: number[][] = [];
  let cur: number[] = [];
  let len = 0;
  toks.forEach((tk, i) => {
    if (cur.length && len + 1 + tk.length > max) {
      out.push(cur);
      cur = [];
      len = 0;
    }
    cur.push(i);
    len += (cur.length > 1 ? 1 : 0) + tk.length;
  });
  if (cur.length) out.push(cur);
  return out;
};

const Word: React.FC<{t: number; at: number; text: string; k: boolean; color: string; kc: string}> = ({t, at, text, k, color, kc}) => {
  const p = tween(t, at - 0.02, 0.1, EASE_OUT);
  // key words land with a small punch (they also get a sound)
  const pk = k ? 1 + 0.22 * (1 - tween(t, at - 0.02, 0.22, EASE_OUT)) : 1;
  return <span style={{opacity: p, color: k ? kc : color, fontWeight: k ? 800 : 600, display: 'inline-block', translate: `0 ${(1 - p) * 10}px`, scale: `${pk}`}}>{text}</span>;
};

/** Side subtitles, stacked beside her head (rendered in the layer behind her, so they tuck behind her hair).
 * Ink mode sits each line on a white label so it reads on the busy wall; a line's label grows word by word. */
const SideSubs: React.FC<{t: number; mode: 'side' | 'ink'}> = ({t, mode}) => {
  if (t < HOOK_END || t >= COACH.at - 0.1 || OVERLAYS.some((w) => inWin(t, w)) || inWin(t, {a: WALL.a - 0.1, b: WALL.b + 0.3})) return null;
  const c = chunkAt(t);
  if (!c || c.test || c === CHUNKS[0] || c === CHUNKS[1]) return null; // the hook lines live on the page
  const ls = lines(c.toks, 9);
  const ink = mode === 'ink';
  const left = c.side === 'L';
  // keep each label clear of her head: long hyphenated words break in two, and a chunk with a long line shrinks
  const disp = (tk: string) => (tk.length > 10 && tk.includes('-') ? tk.split('-').map((x, i, a) => (i < a.length - 1 ? x + '-' : x)) : [tk]);
  const longest = Math.max(...ls.map((ln) => Math.max(ln.map((i) => c.toks[i]).join(' ').length > 10 && ln.length === 1 ? Math.max(...disp(c.toks[ln[0]]).map((x) => x.length)) : ln.map((i) => c.toks[i]).join(' ').length)));
  const fs = Math.min(62, 300 / (0.5 * longest));
  return (
    <div style={{position: 'absolute', top: 630, ...(left ? {left: 54} : {right: 54}), display: 'flex', flexDirection: 'column', alignItems: left ? 'flex-start' : 'flex-end', gap: 8,
      fontFamily: TIGHT, fontSize: fs, lineHeight: 1.0, letterSpacing: -1.4,
      textShadow: ink ? undefined : '0 2px 12px rgba(0,0,0,0.45), 0 0 2px rgba(0,0,0,0.35)'}}>
      {ls.map((ln, li) => {
        const shown = ln.filter((i) => t >= c.times[i] - 0.03);
        if (!shown.length) return null;
        const k0 = tween(t, c.times[ln[0]] - 0.03, 0.14, EASE_OUT);
        return (
          <div key={li} style={{whiteSpace: 'nowrap', ...(ink ? {background: W, borderRadius: 14, padding: '6px 16px 10px', boxShadow: '0 10px 24px -12px rgba(0,0,0,0.45)', opacity: k0, scale: `${lerp(k0, 0.85, 1)}`, transformOrigin: left ? '0% 50%' : '100% 50%'} : {})}}>
            {shown.map((i, j) => (
              <React.Fragment key={i}>
                {j ? ' ' : ''}
                {disp(c.toks[i]).map((part, pi) => (
                  <React.Fragment key={pi}>
                    {pi ? <br /> : null}
                    <Word t={t} at={c.times[i]} text={part} k={c.keys[i]} color={ink ? INK : W} kc={ink ? GREEN_INK : GREEN} />
                  </React.Fragment>
                ))}
              </React.Fragment>
            ))}
          </div>
        );
      })}
    </div>
  );
};

/** Bottom-centre word-by-word subtitles (option C, and over full-screen graphics in every option). */
const CentreSubs: React.FC<{t: number; small?: boolean}> = ({t, small}) => {
  if (t < HOOK_END || t >= V2_END || inWin(t, {a: WALL.a - 0.1, b: WALL.b + 0.3})) return null;
  const c = chunkAt(t);
  if (!c) return null;
  const fs = small ? 46 : 66;
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: small ? 1560 : 1440, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `0 ${fs * 0.26}px`, fontFamily: TIGHT, fontSize: fs, lineHeight: 1.05, letterSpacing: small ? -0.5 : -1.5,
      textShadow: '0 2px 10px rgba(0,0,0,0.6), 0 0 2px rgba(0,0,0,0.5)'}}>
      {c.toks.map((tk, i) => (
        <Word key={i} t={t} at={c.times[i]} text={tk} k={c.keys[i] && !c.test} color={W} kc={GREEN} />
      ))}
    </div>
  );
};

// ------------------------------------------------------------------------------------------------
// "lp" subtitles (as in the landing-page video): words fade up out of a blur, a small white line spread over
// the key phrase in heavy green; a few key words go big behind her head instead
// ------------------------------------------------------------------------------------------------
const LP_GLOW = 'drop-shadow(0 0 18px rgba(46,214,96,0.32)) drop-shadow(0 6px 14px rgba(0,0,0,0.5))';
const LP_SHADOW = '0 2px 12px rgba(0,0,0,0.7), 0 0 3px rgba(0,0,0,0.6)';
const LP_GREEN: React.CSSProperties = {backgroundImage: 'linear-gradient(180deg, #B8FFCB 0%, #4BE77A 42%, #13B13E 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'};
const LP_GREEN_DEEP: React.CSSProperties = {backgroundImage: 'linear-gradient(180deg, #7CF5A0 0%, #2FD862 45%, #0E9C36 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'};
const clean = (x: string) => x.replace(/[,.]$/, '');
const wIn = (t: number, at: number, d = 0.3) => tween(t, at - 0.05, d, EASE_OUT);
const LpSmall: React.FC<{t: number; at: number; text: string; size: number; color?: string; shadow?: boolean}> = ({t, at, text, size, color = W, shadow = true}) => {
  const p = wIn(t, at);
  return (
    <span style={{fontFamily: TIGHT, fontWeight: 600, fontSize: size, color, lineHeight: 1.1, letterSpacing: -0.5, whiteSpace: 'nowrap', display: 'inline-block', textShadow: shadow ? LP_SHADOW : undefined,
      opacity: p, translate: `0 ${(1 - p) * 12}px`, filter: p < 1 ? `blur(${(1 - p) * 8}px)` : undefined}}>{clean(text)}</span>
  );
};
const LpKey: React.FC<{t: number; at: number; text: string; size: number; deep?: boolean}> = ({t, at, text, size, deep}) => {
  const p = wIn(t, at, 0.4);
  return (
    <span style={{fontFamily: MONT, fontWeight: 900, fontSize: size, letterSpacing: -size * 0.035, lineHeight: 0.98, whiteSpace: 'nowrap', display: 'inline-block', ...(deep ? LP_GREEN_DEEP : LP_GREEN),
      opacity: p, translate: `0 ${(1 - p) * size * 0.22}px`, scale: `${lerp(p, 1.1, 1)}`, filter: p < 1 ? `blur(${(1 - p) * 14}px) brightness(${lerp(p, 0.5, 1)})` : undefined}}>{clean(text)}</span>
  );
};
const keyRun = (c: Chunk): [number, number] | null => {
  const i = c.keys.findIndex((k) => k);
  if (i < 0 || c.test) return null;
  let j = i;
  while (j < c.keys.length && c.keys[j] && j - i < 2) j++;
  return [i, j];
};
// top of frame is busy with photos / stickers / chats in these windows: no words behind her head there
const TOP_BUSY = [{a: 0, b: HOOK_END + 0.4}, CAR, PRIYA, BHAV, ...OVERLAYS, {a: WALL.a - 0.2, b: WALL.b + 0.4},
  ...CHATS.map((x) => ({a: x.at - 0.3, b: x.end + 0.4})), {a: COACH.sub - 1, b: 999}];
export const DEPTH = new Set<number>();
(() => {
  let last = -99;
  CHUNKS.forEach((c, n) => {
    const r = keyRun(c);
    if (r && FORCE_DEPTH.includes(c.text)) {
      DEPTH.add(n);
      last = c.s;
      return;
    }
    if (!r || n < 2) return;
    const txt = c.toks.slice(r[0], r[1]).map(clean).join(' ');
    if (txt.length < 4 || txt.length > 12 || c.toks.length - r[1] > 2 || r[0] > 3) return;
    if (TOP_BUSY.some((w) => w.a < c.e + 0.3 && c.s - 0.3 < w.b)) return;
    if (c.s - last < 9) return;
    DEPTH.add(n);
    last = c.s;
  });
})();
const LpSubs: React.FC<{t: number; where: 'behind' | 'top'}> = ({t, where}) => {
  if (t < HOOK_END || t >= V2_END || inWin(t, {a: WALL.a - 0.1, b: WALL.b + 0.3})) return null;
  if (t >= COACH.at - 0.1) return null;
  const c = chunkAt(t);
  if (!c || CHUNKS.indexOf(c) < 2) return null;
  const n = CHUNKS.indexOf(c);
  const out = 1 - tween(t, (CHUNKS[n + 1]?.times[0] ?? c.e + 0.5) - 0.13, 0.1, EASE_IN);
  // a line said just before the testimonial is gone by the time the call fills the screen
  const outT = !c.test && c.e <= TEST.a + 0.01 ? 1 - tween(t, TEST.a - 0.12, 0.1, EASE_IN) : 1;
  if (outT <= 0) return null;
  const r = keyRun(c);
  const depth = DEPTH.has(n);
  if (!depth && where === 'behind') return null;
  const pre = r ? c.toks.slice(0, r[0]) : c.toks;
  const key = r ? c.toks.slice(r[0], r[1]) : [];
  const post = r ? c.toks.slice(r[1]) : [];
  const at = (i: number) => c.times[i];
  const keyText = key.map(clean).join(' ');
  if (depth && where === 'top') {
    // words after the big behind-head word go in front, on her chest, so her head never hides them
    if (!post.length) return null;
    return (
      <div style={{position: 'absolute', left: 0, right: 0, top: 1300, display: 'flex', justifyContent: 'center', alignItems: 'baseline', columnGap: 18, opacity: out * outT}}>
        {post.map((w, i) =>
          c.keys[r![1] + i] ? (
            <span key={i} style={{filter: LP_GLOW}}><LpKey t={t} at={at(r![1] + i)} text={w} size={96} /></span>
          ) : (
            <LpSmall key={i} t={t} at={at(r![1] + i)} text={w} size={50} />
          ),
        )}
      </div>
    );
  }
  if (depth) {
    const size = Math.min(200, 990 / Math.max(4, keyText.length * 0.68));
    return (
      <div style={{position: 'absolute', left: 0, right: 0, top: 520, display: 'flex', justifyContent: 'center', opacity: out * outT}}>
        <div style={{display: 'inline-flex', flexDirection: 'column', alignItems: 'stretch'}}>
          <div style={{display: 'flex', columnGap: 14, paddingLeft: size * 0.06, height: 52}}>
            {pre.map((w, i) => <LpSmall key={i} t={t} at={at(i)} text={w} size={42} color={INK} shadow={false} />)}
          </div>
          <div style={{display: 'flex', justifyContent: 'center', columnGap: size * 0.24, marginTop: -size * 0.1, filter: 'drop-shadow(0 10px 22px rgba(0,0,0,0.28))'}}>
            {key.map((w, i) => <LpKey key={i} t={t} at={at(r![0] + i)} text={w} size={size} deep />)}
          </div>
        </div>
      </div>
    );
  }
  const overlay = OVERLAYS.some((w) => inWin(t, w)) || inWin(t, {a: BA.a - 0.1, b: BA.b + 0.4});
  const size = Math.min(overlay ? 92 : 112, 900 / Math.max(4, keyText.length * 0.72));
  const small = key.length ? 44 : 50;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: overlay ? 1540 : 1290, display: 'flex', justifyContent: 'center', opacity: out * outT}}>
      <div style={{display: 'inline-flex', flexDirection: 'column', alignItems: 'stretch', maxWidth: 960}}>
        {pre.length ? (
          <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: key.length && pre.length > 1 ? 'space-between' : key.length ? 'flex-start' : 'center', columnGap: 16, paddingLeft: key.length ? size * 0.05 : 0, paddingRight: key.length ? size * 0.05 : 0}}>
            {pre.map((w, i) => <LpSmall key={i} t={t} at={at(i)} text={w} size={small} />)}
          </div>
        ) : null}
        {key.length ? (
          <div style={{display: 'flex', justifyContent: 'center', columnGap: size * 0.24, filter: LP_GLOW}}>
            {key.map((w, i) => <LpKey key={i} t={t} at={at(r![0] + i)} text={w} size={size} />)}
          </div>
        ) : null}
        {post.length ? (
          <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: key.length ? 'flex-end' : 'center', columnGap: 14, paddingRight: size * 0.05}}>
            {post.map((w, i) => <LpSmall key={i} t={t} at={at((r ? r[1] : 0) + i)} text={w} size={key.length ? 40 : small} />)}
          </div>
        ) : null}
      </div>
    </div>
  );
};

// ------------------------------------------------------------------------------------------------
// Hook page: "How did a cabin crew member with no kitchen," builds word by word, photos pop in
// ------------------------------------------------------------------------------------------------
const HOOK_WORDS = CHUNKS.slice(0, 2).flatMap((c) => c.toks.map((tk, i) => ({tk, at: c.times[i], k: c.keys[i] || ['cabin', 'crew'].includes(bare(tk))})));
const HOOK_LINES = [[0, 1], [2, 3], [4], [5], [6, 7], [8]];
const Hook: React.FC<{t: number; dark: boolean}> = ({t, dark}) => {
  if (t >= HOOK_END + 0.16) return null;
  // the page slides up off her (with a little motion blur) instead of cutting away
  const out = tween(t, HOOK_END - 0.24, 0.4, EASE_IN);
  const at = (w: string) => HOOK_WORDS.find((x) => bare(x.tk) === w)?.at ?? 0;
  const card = (src: string, a: number, y: number, h: number, pos: string) => {
    if (t < a) return null;
    const k = popAt(t, a);
    return (
      <div style={{position: 'absolute', left: 56, top: y, width: 380, height: h, overflow: 'hidden', borderRadius: 6, scale: `${lerp(Math.min(1.04, k), 0.85, 1)}`, opacity: Math.min(1, k * 3)}}>
        <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos}} />
      </div>
    );
  };
  return (
    <AbsoluteFill style={{translate: `0 ${-out * 660}px`, filter: out > 0.02 ? `blur(${out * 7}px)` : undefined}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 590, background: dark ? '#0D0D0F' : '#FBFBF8', boxShadow: out > 0 ? '0 24px 40px -10px rgba(0,0,0,0.45)' : undefined}} />
      {card('priya/qatar.jpg', at('cabin'), 60, 250, '62% 38%')}
      {card('priya/stock/hotel.jpg', at('kitchen'), 330, 230, '50% 60%')}
      <div style={{position: 'absolute', left: 470, top: 52, fontFamily: TIGHT, fontSize: 86, lineHeight: 0.9, letterSpacing: -2.6}}>
        {HOOK_LINES.map((ln, li) => (
          <div key={li} style={{whiteSpace: 'nowrap'}}>
            {ln.map((i, j) => {
              const w = HOOK_WORDS[i];
              if (!w || t < w.at - 0.02) return null;
              return (
                <span key={i} style={{fontWeight: w.k ? 800 : 500, color: dark ? (w.k ? GREEN : W) : INK}}>
                  {j ? ' ' : ''}
                  {w.tk}
                </span>
              );
            })}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
/** Hook option "none": no page, the Qatar photo as a card above her head, words beside her. */
const HookNone: React.FC<{t: number}> = ({t}) => {
  if (t >= HOOK_END) return null;
  const k = popAt(t, QATAR_NONE.a);
  return (
    <AbsoluteFill>
      {t >= QATAR_NONE.a ? (
        <div style={{position: 'absolute', left: 330, top: 110, width: 420, height: 440, borderRadius: 26, overflow: 'hidden', boxShadow: '0 20px 40px -16px rgba(0,0,0,0.45)', scale: `${lerp(Math.min(1.04, k), 0.8, 1)}`, opacity: Math.min(1, k * 3)}}>
          <Img src={staticFile('priya/qatar.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '62% 40%'}} />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
const HookWordsSide: React.FC<{t: number}> = ({t}) => {
  if (t >= HOOK_END) return null;
  const c = CHUNKS[t < CHUNKS[1].times[0] - 0.03 ? 0 : 1];
  return (
    <div style={{position: 'absolute', top: 640, left: c === CHUNKS[0] ? 64 : 776, fontFamily: TIGHT, fontSize: 64, lineHeight: 0.98, letterSpacing: -1.6, textShadow: '0 2px 12px rgba(0,0,0,0.45)'}}>
      {lines(c.toks, 9).map((ln, li) => (
        <div key={li} style={{whiteSpace: 'nowrap'}}>
          {ln.map((i, j) => (
            <React.Fragment key={i}>
              {j ? ' ' : ''}
              <Word t={t} at={c.times[i]} text={c.toks[i]} k={c.keys[i] || ['cabin', 'crew'].includes(bare(c.toks[i]))} color={W} kc={GREEN} />
            </React.Fragment>
          ))}
        </div>
      ))}
    </div>
  );
};

// ------------------------------------------------------------------------------------------------
// Photo carousel above her head (or single pop cards)
// ------------------------------------------------------------------------------------------------
const Carousel: React.FC<{t: number; mode: 'carousel' | 'pop'}> = ({t, mode}) => {
  if (t < CAR.a || t > CAR.b + 0.4) return null;
  const out = tween(t, CAR.b, 0.35, EASE_IN);
  if (mode === 'pop') {
    let i = 0;
    CARDS.forEach((c, j) => {
      if (t >= c.at) i = j;
    });
    const k = popAt(t, CARDS[i].at);
    return (
      <div style={{position: 'absolute', left: 300, top: 96, width: 480, height: 450, borderRadius: 26, overflow: 'hidden', boxShadow: '0 20px 40px -16px rgba(0,0,0,0.45)', opacity: Math.min(1, k * 3) * (1 - out), scale: `${lerp(Math.min(1.04, k), 0.82, 1)}`}}>
        <Img src={staticFile(CARDS[i].src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </div>
    );
  }
  // carousel: the strip slides left; the card being talked about sits in the middle, bigger
  let p = -0.6;
  CARDS.forEach((c, j) => {
    p += (j === 0 ? 0.6 : 1) * tween(t, c.at - 0.05, 0.5, EASE_OUT);
  });
  const enter = tween(t, CAR.a, 0.4, EASE_OUT);
  return (
    <AbsoluteFill style={{opacity: 1 - out}}>
      {CARDS.map((c, j) => {
        const d = j - p; // 0 = centre
        const ad = Math.abs(d);
        const w = lerp(clamp(1 - ad), 250, 380);
        const h = lerp(clamp(1 - ad), 330, 440);
        const x = 540 + d * 360 - w / 2 + (1 - enter) * 500;
        if (x > 1200 || x + w < -100) return null;
        return (
          <div key={c.src} style={{position: 'absolute', left: x, top: 100 + (440 - h) / 2, width: w, height: h, borderRadius: 28, overflow: 'hidden', boxShadow: '0 18px 36px -14px rgba(0,0,0,0.45)', opacity: lerp(clamp(1 - ad + 0.6), 0.55, 1), zIndex: Math.round(10 - ad * 3)}}>
            <Img src={staticFile(c.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------
// Stickers with handwritten labels
// ------------------------------------------------------------------------------------------------
const HandArrow: React.FC<{x: number; y: number; flip?: boolean; d: number; color: string; rot?: number}> = ({x, y, flip, d, color, rot}) => (
  <svg width={150} height={120} viewBox="0 0 150 120" style={{position: 'absolute', left: x, top: y, scale: flip ? '-1 1' : undefined, rotate: rot ? `${rot}deg` : undefined}}>
    {/* white underlay so the arrow reads on the busy wall */}
    <path d="M12 14 C 70 10, 118 40, 120 100" fill="none" stroke="#fff" strokeWidth={14} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
    <path d="M100 84 L120 104 L136 80" fill="none" stroke="#fff" strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" opacity={d > 0.85 ? 1 : 0} />
    <path d="M12 14 C 70 10, 118 40, 120 100" fill="none" stroke={color} strokeWidth={6} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
    <path d="M100 84 L120 104 L136 80" fill="none" stroke={color} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" opacity={d > 0.85 ? 1 : 0} />
  </svg>
);
const Hand: React.FC<{x: number; y: number; lines: string[]; t: number; at: number; color?: string; size?: number}> = ({x, y, lines: ls, t, at, color = INK, size = 72}) => {
  const p = tween(t, at, 0.45, EASE_OUT);
  return (
    <div style={{position: 'absolute', left: x, top: y, fontFamily: HAND, fontWeight: 700, fontSize: size, lineHeight: 0.92, color, clipPath: `inset(-30px ${(1 - p) * 100}% -30px -30px)`,
      ...(color === INK ? {background: W, borderRadius: 18, padding: '10px 20px 14px', boxShadow: '0 12px 28px -12px rgba(0,0,0,0.5)'} : {textShadow: '0 2px 10px rgba(0,0,0,0.45)'})}}>
      {ls.map((l, i) => (
        <div key={i}>{l}</div>
      ))}
    </div>
  );
};
// Curved arrow from a name tag to the person it names: starts at the tag, head lands on the person.
type Pt = [number, number];
const Connector: React.FC<{from: Pt; c1: Pt; c2: Pt; to: Pt; d: number; color: string}> = ({from, c1, c2, to, d, color}) => {
  const path = `M${from[0]} ${from[1]} C ${c1[0]} ${c1[1]}, ${c2[0]} ${c2[1]}, ${to[0]} ${to[1]}`;
  const ang = Math.atan2(to[1] - c2[1], to[0] - c2[0]);
  const L = 26, A = 0.55;
  const head = `M${to[0] - L * Math.cos(ang - A)} ${to[1] - L * Math.sin(ang - A)} L${to[0]} ${to[1]} L${to[0] - L * Math.cos(ang + A)} ${to[1] - L * Math.sin(ang + A)}`;
  const hv = d > 0.9 ? 1 : 0;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
      <path d={path} fill="none" stroke="#fff" strokeWidth={15} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
      <path d={head} fill="none" stroke="#fff" strokeWidth={15} strokeLinecap="round" strokeLinejoin="round" opacity={hv} />
      <path d={path} fill="none" stroke={color} strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
      <path d={head} fill="none" stroke={color} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" opacity={hv} />
    </svg>
  );
};
type TagMode = 'hand' | 'blocks' | 'pill' | 'bar';
const NameTag: React.FC<{t: number; at: number; name: string; role: string; mode: TagMode; align?: 'left' | 'right' | 'center'}> = ({t, at, name, role, mode, align = 'left'}) => {
  const p = tween(t, at, 0.4, EASE_OUT);
  const p2 = tween(t, at + 0.12, 0.4, EASE_OUT);
  const ai = align === 'right' ? 'flex-end' : align === 'center' ? 'center' : 'flex-start';
  const sh = '0 14px 30px -12px rgba(0,0,0,0.5)';
  if (mode === 'blocks') {
    return (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: ai, gap: 6}}>
        <div style={{background: COACH_GREEN, color: W, fontFamily: TIGHT, fontWeight: 800, fontSize: 64, lineHeight: 1, padding: '10px 22px 14px', borderRadius: 12, boxShadow: sh, clipPath: `inset(0 ${(1 - p) * 100}% 0 0 round 12px)`}}>{name}</div>
        <div style={{background: '#111', color: W, fontFamily: TIGHT, fontWeight: 600, fontSize: 36, lineHeight: 1, padding: '10px 18px 12px', borderRadius: 10, boxShadow: sh, clipPath: `inset(0 ${(1 - p2) * 100}% 0 0 round 10px)`}}>{role}</div>
      </div>
    );
  }
  if (mode === 'pill') {
    return (
      <div style={{display: 'flex', justifyContent: ai}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16, background: W, borderRadius: 999, padding: '14px 30px 16px 22px', boxShadow: sh, fontFamily: TIGHT, fontSize: 42, lineHeight: 1, opacity: Math.min(1, p * 2), scale: `${lerp(p, 0.8, 1)}`}}>
          <div style={{width: 22, height: 22, borderRadius: 99, background: COACH_GREEN}} />
          <span style={{fontWeight: 800, color: INK}}>{name}</span>
          <span style={{fontWeight: 500, color: '#7A7A7A'}}>{role}</span>
        </div>
      </div>
    );
  }
  // bar: white card with a green accent bar on the left
  return (
    <div style={{display: 'flex', justifyContent: ai}}>
      <div style={{display: 'flex', background: W, borderRadius: 14, overflow: 'hidden', boxShadow: sh, translate: `${(1 - p) * (align === 'right' ? 60 : -60)}px 0`, opacity: Math.min(1, p * 2)}}>
        <div style={{width: 14, background: COACH_GREEN}} />
        <div style={{padding: '16px 28px 18px 22px', fontFamily: TIGHT, lineHeight: 1.05}}>
          <div style={{fontWeight: 800, fontSize: 56, color: INK}}>{name}</div>
          <div style={{fontWeight: 600, fontSize: 32, color: GREEN_INK, marginTop: 6}}>{role}</div>
        </div>
      </div>
    </div>
  );
};
const OUTLINE = 'drop-shadow(6px 0 0 #fff) drop-shadow(-6px 0 0 #fff) drop-shadow(0 6px 0 #fff) drop-shadow(0 -6px 0 #fff) drop-shadow(0 16px 24px rgba(0,0,0,0.35))';
const PriyaSticker: React.FC<{t: number; mode: 'cutout' | 'card'; tag: TagMode}> = ({t, mode, tag}) => {
  if (t < PRIYA.a || t > PRIYA.b + 0.3) return null;
  const k = popAt(t, PRIYA.a);
  const o = 1 - tween(t, PRIYA.b, 0.3, EASE_IN);
  const d = tween(t, PRIYA.a + 0.35, 0.5, EASE_OUT);
  if (mode === 'card') {
    return (
      <AbsoluteFill style={{opacity: o}}>
        <div style={{position: 'absolute', left: 640, top: 90, width: 360, padding: 10, paddingBottom: 14, background: W, borderRadius: 10, boxShadow: '0 20px 40px -14px rgba(0,0,0,0.45)', scale: `${lerp(Math.min(1.05, k), 0.6, 1)}`, opacity: Math.min(1, k * 3)}}>
          <div style={{width: 340, height: 360, overflow: 'hidden', borderRadius: 4}}>
            <Img src={staticFile('priya/qatar.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '64% 42%'}} />
          </div>
          <div style={{fontFamily: HAND, fontWeight: 700, fontSize: 50, color: INK, textAlign: 'center', marginTop: 6}}>Priya, cabin crew</div>
        </div>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', right: 26, top: 60, height: 560, scale: `${lerp(Math.min(1.05, k), 0.6, 1)}`, opacity: Math.min(1, k * 3), transformOrigin: '50% 100%'}}>
        <Img src={staticFile('priya/priya_dress_cut.png')} style={{height: 560, filter: OUTLINE}} />
      </div>
      {tag === 'hand' ? (
        <>
          <Hand x={400} y={110} lines={['Priya,', 'cabin crew']} t={t} at={PRIYA.a + 0.25} />
          <HandArrow x={630} y={262} d={d} color={GREEN_INK} />
        </>
      ) : (
        <>
          <div style={{position: 'absolute', right: 390, top: tag === 'pill' ? 300 : 260}}>
            <NameTag t={t} at={PRIYA.a + 0.25} name="Priya" role="Cabin crew" mode={tag} align="right" />
          </div>
          <Connector from={[600, 428]} c1={[615, 530]} c2={[790, 560]} to={[868, 470]} d={d} color={COACH_GREEN} />
        </>
      )}
    </AbsoluteFill>
  );
};
const BhavikaTag: React.FC<{t: number; mode: 'cutout' | 'card'; tag: TagMode}> = ({t, mode, tag}) => {
  if (t < BHAV.a || t > BHAV.b + 0.3) return null;
  const o = 1 - tween(t, BHAV.b, 0.3, EASE_IN);
  const d = tween(t, BHAV.a + 0.3, 0.5, EASE_OUT);
  if (mode === 'card') {
    const k = popAt(t, BHAV.a);
    return (
      <div style={{position: 'absolute', left: 0, right: 0, top: 470, display: 'flex', justifyContent: 'center', opacity: o * Math.min(1, k * 3), scale: `${lerp(Math.min(1.05, k), 0.7, 1)}`}}>
        <div style={{padding: '12px 26px', borderRadius: 999, background: W, fontFamily: TIGHT, fontWeight: 700, fontSize: 36, color: INK, boxShadow: '0 12px 30px -12px rgba(0,0,0,0.5)'}}>
          Bhavika <span style={{color: '#8A8A8A', fontWeight: 500}}>· Founder, PeakX</span>
        </div>
      </div>
    );
  }
  return (
    <AbsoluteFill style={{opacity: o}}>
      {tag === 'hand' ? (
        <>
          <Hand x={700} y={300} lines={['Bhavika,', 'Founder of', 'PeakX']} t={t} at={BHAV.a + 0.1} />
          <HandArrow x={600} y={480} d={d} color={GREEN_INK} flip />
        </>
      ) : (
        <>
          <div style={{position: 'absolute', left: 0, right: 0, top: tag === 'pill' ? 480 : 380}}>
            <NameTag t={t} at={BHAV.a + 0.1} name="Bhavika" role="Founder, PeakX" mode={tag} align="center" />
          </div>
          <Connector from={[692, 496]} c1={[800, 496]} c2={[800, 640]} to={[700, 686]} d={d} color={COACH_GREEN} />
        </>
      )}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------
// End card: a PeakX-green slash wipes into the logo card
// ------------------------------------------------------------------------------------------------
const EndCard: React.FC<{t: number; mode: 'button' | 'tagline'}> = ({t, mode}) => {
  if (t < V2_END - 0.02) return null;
  const s = (t - V2_END) / 0.42; // slash sweep progress
  const cardIn = tween(t, V2_END + 0.18, 0.01);
  const k = popAt(t, V2_END + 0.45);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: '#050505', opacity: cardIn}} />
      {s < 1.2 ? (
        <div style={{position: 'absolute', left: lerp(clamp(s), -1600, 1300), top: -400, width: 700, height: 2800, background: GREEN, rotate: '22deg'}} />
      ) : null}
      {cardIn > 0 ? (
        <AbsoluteFill style={{display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 46, opacity: Math.min(1, k * 3)}}>
          <Img src={staticFile('priya/peakx_key.png')} style={{width: 760, scale: `${lerp(Math.min(1.04, k), 0.85, 1)}`}} />
          {mode === 'tagline' ? (
            <div style={{fontFamily: TIGHT, fontWeight: 600, fontSize: 52, letterSpacing: -1.2, color: W, textAlign: 'center', lineHeight: 1.1}}>
              Coaching built<br />around <span style={{color: GREEN, fontWeight: 800}}>your life.</span>
            </div>
          ) : null}
          <div style={{padding: '22px 48px', borderRadius: 999, background: GREEN, fontFamily: TIGHT, fontWeight: 800, fontSize: 46, color: '#06130A', letterSpacing: -0.5}}>Comment “COACH”</div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------
// Her (SDR preview only; the HDR compositor rebuilds her from the original clips)
// ------------------------------------------------------------------------------------------------
const HerPreview: React.FC<{t: number}> = ({t}) => (
  <AbsoluteFill style={{scale: `${zoom2(t)}`, transformOrigin: `${ZOOM_ORIGIN.x}px ${ZOOM_ORIGIN.y}px`}}>
    <Sequence durationInFrames={Math.round(S0 * FPS)} layout="none">
      <OffthreadVideo src={staticFile('priya/footage_1080.mp4')} muted style={{width: 1080, height: 1920}} />
    </Sequence>
    <Sequence from={Math.round((S0 + G) * FPS)} layout="none">
      <OffthreadVideo src={staticFile('priya/footage_1080.mp4')} startFrom={Math.round(S0 * FPS)} muted style={{width: 1080, height: 1920}} />
    </Sequence>
  </AbsoluteFill>
);

export const PriyaV2: React.FC<V2Opts> = ({subMode = 'lp', hookMode = 'dark', photoMode = 'carousel', stickerMode = 'cutout', endMode = 'button', tagMode = 'blocks', layer = 'all'}) => {
  const t = useCurrentFrame() / FPS;
  const all = layer === 'all';
  const side = subMode !== 'centre' && subMode !== 'lp';
  const lpm = subMode === 'lp';
  const overlay = OVERLAYS.some((w) => inWin(t, w));
  const behind = (
    <>
      {side ? <SideSubs t={t} mode={subMode === 'ink' ? 'ink' : 'side'} /> : null}
      {lpm ? <LpSubs t={t} where="behind" /> : null}
      {hookMode === 'none' ? <HookWordsSide t={t} /> : null}
      <AbsoluteFill style={{scale: `${zoom2(t)}`, transformOrigin: `${ZOOM_ORIGIN.x}px ${ZOOM_ORIGIN.y}px`}}>
        <BehindCoach t={t} color={COACH_GREEN} stroke={16} />
      </AbsoluteFill>
    </>
  );
  const front = (
    <>
      {hookMode === 'none' ? <HookNone t={t} /> : <Hook t={t} dark={hookMode === 'dark'} />}
      <Carousel t={t} mode={photoMode} />
      <PriyaSticker t={t} mode={stickerMode} tag={tagMode} />
      <BhavikaTag t={t} mode={stickerMode} tag={tagMode} />
      <Gym t={t} />
      <WallFeed t={t} />
      {CHATS.map((s, i) => (
        <Chat key={i} t={t} s={s} />
      ))}
      <BeforeAfter t={t} stat />
      <Numbers t={t} mode="stat" />
      <Testimonial t={t} />
    </>
  );
  const top = (
    <>
      {lpm ? <LpSubs t={t} where="top" /> : !side || overlay ? <CentreSubs t={t} small={overlay} /> : null}
      <EndCard t={t} mode={endMode} />
    </>
  );
  if (layer === 'behind') return <AbsoluteFill>{behind}</AbsoluteFill>;
  if (layer === 'front') return <AbsoluteFill>{front}</AbsoluteFill>;
  if (layer === 'top') return <AbsoluteFill>{top}</AbsoluteFill>;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {all ? <HerPreview t={t} /> : null}
      {behind}
      {front}
      {top}
    </AbsoluteFill>
  );
};
void ANTON;
void GROT;

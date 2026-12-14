const { chromium, devices } = require('playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 3 });
  const p = await ctx.newPage();
  await p.goto('https://www.shaadimangalam.com/kundli-match', { waitUntil: 'networkidle', timeout: 60000 });
  await p.waitForTimeout(1500);
  // header screenshot (fixed) at top
  await p.screenshot({ path: '/tmp/claude-0/km/st/header.png', clip: { x: 0, y: 0, width: 390, height: 64 } });
  await p.addStyleTag({ content: 'header, nav, [class*="chat" i], [id*="chat" i], .goog-te-banner-frame{display:none!important} body{top:0!important}' });
  // hide anything fixed/sticky
  await p.evaluate(() => { for (const e of document.querySelectorAll('*')) { const s = getComputedStyle(e); if (s.position === 'fixed' || s.position === 'sticky') e.style.setProperty('display', 'none', 'important'); } });
  await p.waitForTimeout(500);
  const meta = [];
  let n = 0;
  async function snap(tag) {
    const boxes = await p.evaluate(() => {
      const r = s => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return [b.x, b.y + scrollY, b.width, b.height]; };
      const ins = [...document.querySelectorAll('input[placeholder^="e.g. A"], input[type=date], input[type=time]')].map(e => { const b = e.getBoundingClientRect(); return [b.x, b.y + scrollY, b.width, b.height]; });
      const btn = [...document.querySelectorAll('button')].find(x => /Match Kundli/.test(x.innerText)); const bb = btn ? btn.getBoundingClientRect() : null;
      const res = [...document.querySelectorAll('*')].find(x => /GUNA MILAN RESULT/i.test(x.innerText || '') && x.children.length < 3);
      const rb = res ? res.getBoundingClientRect() : null;
      return { ins, btn: bb ? [bb.x, bb.y + scrollY, bb.width, bb.height] : null, res: rb ? [rb.x, rb.y + scrollY, rb.width, rb.height] : null, H: document.documentElement.scrollHeight };
    });
    const f = `/tmp/claude-0/km/st/s${String(n).padStart(2, '0')}.png`;
    await p.screenshot({ path: f, fullPage: true });
    meta.push({ f, tag, ...boxes }); n++;
  }
  await snap('empty');
  const names = p.locator('input[placeholder^="e.g. A"]');
  const d = p.locator('input[type=date]'), t = p.locator('input[type=time]');
  for (const k of ['Ar', 'Arju', 'Arjun']) { await names.nth(0).fill(k); await snap('gname'); }
  await d.nth(0).fill('1996-05-21'); await snap('gdate');
  await t.nth(0).fill('07:30'); await p.waitForTimeout(800); await snap('gtime');
  for (const k of ['Aa', 'Aart', 'Aarti']) { await names.nth(1).fill(k); await snap('bname'); }
  await d.nth(1).fill('1999-10-06'); await snap('bdate');
  await t.nth(1).fill('18:45'); await p.waitForTimeout(800); await snap('btime');
  await p.locator('button', { hasText: /Match Kundli/ }).last().click(); await p.waitForTimeout(3000);
  await p.evaluate(() => { for (const e of document.querySelectorAll('*')) { const s = getComputedStyle(e); if (s.position === 'fixed' || s.position === 'sticky') e.style.setProperty('display', 'none', 'important'); } });
  await snap('result');
  fs.writeFileSync('/tmp/claude-0/km/st/meta.json', JSON.stringify(meta, null, 1));
  console.log(meta.map(m => m.tag + ' H=' + m.H + ' res=' + JSON.stringify(m.res) + ' btn=' + JSON.stringify(m.btn)).join('\n'));
  console.log(JSON.stringify(meta[0].ins));
  console.log((await p.evaluate(() => document.body.innerText)).match(/share \d+\/36[^\n]*\n[^\n]*/)?.[0]);
  await b.close();
})();

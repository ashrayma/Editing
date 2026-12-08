// Quick frame check without a full render: seek the GSAP timeline + videos, screenshot at small scale.
//   node preview.js <out_prefix> t1 t2 ...
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const out = process.argv[2];
  const times = process.argv.slice(3).map(Number);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 0.25 });
  await p.goto('file://' + path.resolve(__dirname, 'reel/index.html'));
  await p.waitForTimeout(800);
  for (const t of times) {
    await p.evaluate(async (t) => {
      document.querySelectorAll('.clip').forEach(el => {
        const s = +el.dataset.start, d = +el.dataset.duration;
        el.style.visibility = (t >= s && t < s + d) ? 'visible' : 'hidden';
      });
      const vs = [...document.querySelectorAll('video')];
      await Promise.all(vs.map(v => new Promise(r => {
        const s = +v.dataset.start;
        const tt = Math.max(0, Math.min(t - s, (v.duration || 99) - 0.05));
        if (Math.abs(v.currentTime - tt) < 0.01) return r();
        v.addEventListener('seeked', r, { once: true });
        v.currentTime = tt;
        setTimeout(r, 1500);
      })));
      window.__timelines.root.seek(t, false);
    }, t);
    await p.waitForTimeout(150);
    await p.screenshot({ path: `${out}_${String(t.toFixed(1)).padStart(5, '0')}.png` });
  }
  await b.close();
})();

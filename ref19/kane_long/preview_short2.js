// Contact sheet of still frames at absolute times (seconds):  node preview.js out/sheet.png 1.5 20 ...
const { chromium } = require('playwright');
const path = require('path');
const chunks = require('./out/short2_chunks.json');
(async () => {
  const [out, ...times] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  let cur = -1;
  const shots = [];
  for (const ts of times) {
    const t = +ts;
    const k = chunks.findIndex(([a, c]) => t >= a && t < c);
    if (k !== cur) { await p.goto('file://' + path.join(__dirname, 'hf_short2', 'c' + k, 'index.html')); await p.waitForTimeout(900); cur = k; }
    const lt = t - chunks[k][0];
    await p.evaluate(async (t) => {
      const tl = window.__timelines.root; tl.seek(t, false);
      const vids = [];
      document.querySelectorAll('[data-start]').forEach((el) => {
        const s = +el.dataset.start, d = +el.dataset.duration;
        const on = t >= s && t < s + d;
        el.style.visibility = on ? '' : 'hidden';
        if (el.tagName === 'VIDEO' && on) { vids.push(new Promise(r => { el.addEventListener('seeked', r, { once: true }); setTimeout(r, 5000); })); el.preload="auto"; el.currentTime = (+el.dataset.mediaStart || 0) + t - s; }
      });
      await Promise.all(vids);
    }, lt);
    await p.waitForTimeout(150);
    shots.push(await p.screenshot({ type: 'jpeg', quality: 70 }));
  }
  const cols = 6, tw = 270, th = 480;
  const tp = await b.newPage({ viewport: { width: tw * cols, height: (th + 24) * Math.ceil(shots.length / cols) } });
  const imgs = shots.map((s, k) => `<div style="display:inline-block;width:${tw}px;height:${th + 24}px"><img src="data:image/jpeg;base64,${s.toString('base64')}" style="width:${tw}px;height:${th}px"><div style="font:15px sans-serif;color:#fff">${times[k]}s</div></div>`).join('');
  await tp.setContent(`<body style="margin:0;background:#222;font-size:0">${imgs}</body>`);
  await tp.screenshot({ path: out, fullPage: true });
  await b.close();
})();

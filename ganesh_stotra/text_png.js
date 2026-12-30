// Lyric PNGs. FONTS=<node_modules> node text_png.js
const {chromium}=require('playwright'),fs=require('fs');(async()=>{
const F=(process.env.FONTS||__dirname+'/node_modules')+'/@fontsource/yatra-one/files/yatra-one-devanagari-400-normal.woff2';
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:160}});
await p.setContent(`<style>@font-face{font-family:Y;src:url(data:font/woff2;base64,${fs.readFileSync(F).toString('base64')})}body{margin:0}#t{width:1080px;height:160px;display:flex;align-items:center;justify-content:center;color:#fff;font-family:Y;white-space:nowrap}</style><div id=t>श्री</div>`);
await p.evaluate(()=>document.fonts.ready);
const shot=async(s,f,z)=>{const w=await p.evaluate(([s,z])=>{t.style.fontSize=z+'px';t.textContent=s;const r=document.createRange();r.selectNodeContents(t);return r.getBoundingClientRect().width},[s,z]);console.log(f,Math.round(w));await p.screenshot({path:`${__dirname}/assets/text/${f}.png`,omitBackground:true})};
const L=fs.readFileSync(__dirname+'/timing.txt','utf8').trim().split('\n');
for(let i=0;i<L.length;i++)await shot(L[i].split('|')[2],i,74);
await shot('॥ ॐ गं गणपतये नमः ॥','title',84);await b.close()})()

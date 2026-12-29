const {chromium}=require('playwright'),fs=require('fs');(async()=>{
const F=(process.env.FONTS||__dirname+'/node_modules')+'/@fontsource/';const b64=p=>fs.readFileSync(F+p).toString('base64');
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:140}});
await p.setContent(`<style>@font-face{font-family:Y;src:url(data:font/woff2;base64,${b64('yatra-one/files/yatra-one-devanagari-400-normal.woff2')})}
@font-face{font-family:M;src:url(data:font/woff2;base64,${b64('mukta/files/mukta-latin-500-normal.woff2')})}
body{margin:0;background:transparent}#t{width:1080px;height:140px;display:flex;align-items:center;justify-content:center;color:#fff;font:66px Y;white-space:nowrap}</style><div id=t>श्री</div><span style="font-family:M">a</span>`);
await p.evaluate(()=>document.fonts.ready);
const shot=async(s,f,css='')=>{const w=await p.evaluate(([s,css])=>{t.style.cssText=css;t.textContent=s;const r=document.createRange();r.selectNodeContents(t);return r.getBoundingClientRect().width},[s,css]);if(w>930)console.log('WIDE',w,s);await p.screenshot({path:f,omitBackground:true,clip:{x:0,y:0,width:1080,height:140}})};
const L=fs.readFileSync(__dirname+'/lyrics.txt','utf8').trim().split('\n');
for(let i=0;i<L.length;i++){const h=L[i].split('|');for(let j=0;j<2;j++)await shot(h[j],`${__dirname}/assets/lyrics/${i}_${j}.png`)}
await shot('Visuals: @devotional_folks',__dirname+'/assets/lyrics/credit.png','font:500 28px M');
await shot('॥ श्री हनुमान चालीसा ॥',__dirname+'/assets/lyrics/title.png','font-size:46px');
await b.close()})()

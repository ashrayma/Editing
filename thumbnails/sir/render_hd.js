// node render.js c1 c2 -> final/<name>.png
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1.5});
for(const v of process.argv.slice(2)){await p.goto(`file://${__dirname}/${v}.html`);await p.evaluate(()=>document.fonts.ready);await p.locator('#t').screenshot({path:`${__dirname}/final/${v}.png`})}await b.close()})()

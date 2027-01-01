// node render.js -> final/Kane_spam.png at 1280x720
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1280,height:720}});
await p.goto('file://'+__dirname+'/thumb.html');await p.evaluate(()=>document.fonts.ready);await p.locator('#t').screenshot({path:__dirname+'/final/Kane_spam.png'});await b.close()})()

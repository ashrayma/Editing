const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const sc of [1,2]){const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:sc});
await p.goto('file://'+__dirname+'/thumb4.html');await p.waitForTimeout(700);
await p.screenshot({path:`GG_V4${sc==2?'_HD':''}.png`});await p.close();}
await b.close();})();

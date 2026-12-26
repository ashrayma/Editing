const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const [v,sc] of [['A',1],['B',1],['A',2],['B',2]]){const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:sc});
await p.goto('file://'+__dirname+'/thumb.html#'+v);await p.waitForTimeout(500);
await p.screenshot({path:`GG_Right_${v}${sc==2?'_HD':''}.png`});await p.close();}
await b.close();})();

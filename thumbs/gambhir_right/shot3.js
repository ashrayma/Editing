const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const [v,sc] of [['R',1],['Y',1],['R',2],['Y',2]]){const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:sc});
await p.goto('file://'+__dirname+'/thumb3.html#'+v);await p.waitForTimeout(600);
await p.screenshot({path:`GG_Pro_${v}${sc==2?'_HD':''}.png`});await p.close();}
await b.close();})();

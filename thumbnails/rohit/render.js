// node render.js -> final/*.png at 1280x720
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1280,height:2160}});
await p.goto('file://'+__dirname+'/thumbs.html');await p.evaluate(()=>document.fonts.ready);
for(const [i,n] of [['a','A_finished'],['b','B_sacked_captain'],['c','C_years']])await p.locator('#'+i).screenshot({path:`${__dirname}/final/${n}.png`});await b.close()})()

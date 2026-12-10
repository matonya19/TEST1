const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+__dirname+'/cover.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
require('fs').mkdirSync(__dirname+'/../../png/cover',{recursive:true});
await p.screenshot({path:__dirname+'/../../png/cover/textura-connect-cover.png'});await b.close();})();

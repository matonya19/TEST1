const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const k of ['a','b','c']){const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+__dirname+`/cover-${k}.html`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.screenshot({path:__dirname+`/../../png/cover/textura-connect-cover-${k}.png`});await p.close();}
await b.close();})();

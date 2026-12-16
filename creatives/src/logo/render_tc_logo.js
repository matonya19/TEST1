const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();
for(const n of ['orange','gold']){const p=await b.newPage({viewport:{width:2200,height:900}});
await p.goto('file://'+path.join(__dirname,`tc-${n}.html`));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.locator('#L').screenshot({path:path.join(__dirname,'..','..','png','logo',`textura-connect-white-${n}.png`),omitBackground:true});}
await b.close();})();

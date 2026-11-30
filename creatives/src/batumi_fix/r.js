const { chromium } = require('playwright'); const path=require('path');
(async()=>{const b=await chromium.launch();
for (const [n,h] of [['story',1920],['post',1350]]){const p=await b.newPage({viewport:{width:1080,height:h}});
await p.goto('file://'+path.join(__dirname,n+'.html'));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
await p.screenshot({path:path.join(__dirname,'..','..','png',`bus-en-findyourpeople-${n=='story'?'9x16':'4x5'}.png`)});}
await b.close();})();

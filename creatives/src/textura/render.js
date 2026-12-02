const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for (const [f,h] of [['4x5',1350],['9x16',1920]]){const p=await b.newPage({viewport:{width:1080,height:h}});
await p.goto('file://'+__dirname+`/talks-${f}.html`);await p.waitForTimeout(500);
await p.screenshot({path:__dirname+`/../../png/textura/talks-sofia-polina-${f}.png`});}
await b.close();})();

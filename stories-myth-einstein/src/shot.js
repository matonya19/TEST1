const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
for(const id of ['1','2','3']){await pg.goto(`file://${process.cwd()}/s.html?id=${id}`);await pg.waitForFunction('window.ready');await pg.screenshot({path:`story_${id}.png`});}
await b.close()})();

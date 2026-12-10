const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const b=await chromium.launch();const d=path.join(__dirname,'deck_connect');const out=path.join(__dirname,'..','..','png','deck_connect');
fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const plan=JSON.parse(fs.readFileSync(path.join(d,'plan.json')));
for(const f of plan){if(f.startsWith('@'))continue;const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+path.join(d,f));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(700);
await p.screenshot({path:path.join(out,f.replace('.html','.png'))});await p.close();}
await b.close();})();

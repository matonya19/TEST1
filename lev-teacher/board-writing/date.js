const {chromium}=require('playwright');const fs=require('fs');
const B='/tmp/claude-0/-home-user-TEST1/513f869e-9292-59bf-9428-803d9243f8db/scratchpad/build/node_modules/@fontsource/caveat/';
const css=['cyrillic-600','latin-600'].map(s=>`@import url("${B}${s}.css");`).join('');
const t=process.argv[2],file=process.argv[3],fs_=process.argv[4]||'112';
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:768,height:1344}});
fs.writeFileSync('d.html',`<style>${css}*{margin:0}body{width:768px;height:1344px;background:transparent}
.t{position:absolute;left:0;top:0;font:600 ${fs_}px Caveat;color:#d9f6ff;white-space:nowrap;text-shadow:0 0 6px rgba(160,230,255,.9),0 0 16px rgba(120,200,255,.6);transform:rotate(-2deg);transform-origin:left}</style><div class=t id=t>${t}</div>`);
await pg.goto('file://'+process.cwd()+'/d.html');await pg.waitForTimeout(700);
const r=await pg.evaluate(()=>{const e=document.getElementById('t').getBoundingClientRect();return [e.x,e.y,e.width,e.height]});
await pg.screenshot({path:file,omitBackground:true,clip:{x:0,y:0,width:Math.ceil(r[2])+40,height:Math.ceil(r[3])+40}});console.log(r);await b.close();})();

const {chromium}=require('playwright');const fs=require('fs');
const B='/tmp/claude-0/-home-user-TEST1/513f869e-9292-59bf-9428-803d9243f8db/scratchpad/build/node_modules/@fontsource/';
const css=['onest/cyrillic-800','onest/latin-800','onest/cyrillic-900','onest/latin-900','onest/cyrillic-700'].map(s=>`@import url("${B}${s}.css");`).join('');
const d=f=>'data:image/png;base64,'+fs.readFileSync(f).toString('base64');
const html=`<!doctype html><meta charset=utf-8><style>${css}*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:Onest;background:#1f4fc0 url(${d('bga.png')}) center/cover;color:#fff}
.logo{position:absolute;top:50px;right:60px}.logo img{height:52px}
.h{position:absolute;left:60px;top:105px;font:900 118px/1.0 Onest;letter-spacing:-3px;text-shadow:0 8px 30px rgba(0,20,100,.35)}
.pill{display:inline-block;padding:0 26px 6px;border-radius:28px;background:#ffd23c;color:#0d1b3d;text-shadow:none}
.big{position:absolute;left:44px;top:350px;font:900 270px/.95 Onest;letter-spacing:-12px;color:#ffd23c;text-shadow:0 14px 0 rgba(0,20,90,.35),0 30px 50px rgba(0,10,80,.35)}
.under{position:absolute;left:62px;top:625px;font:800 48px/1.2 Onest;text-shadow:0 4px 20px rgba(0,20,100,.45)}
.kids{position:absolute;left:60px;top:215px;width:960px;filter:drop-shadow(0 30px 40px rgba(0,10,80,.4))}
.date{position:absolute;left:0;right:0;bottom:0;height:96px;text-align:center;font:800 44px/96px Onest;background:#0d1b3d}</style>
<div class=logo><img src="${d('logo_w.png')}"></div>
<div class=h>С другом<br>в <span class=pill>SHKOLA?</span></div>
<div class=big>−50%</div>
<div class=under>каждому на&nbsp;первый месяц обучения</div>
<img class=kids src="${d('kids_real_cut.png')}">
<div class=date>До 31 декабря включительно</div>`;
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1350}});
fs.writeFileSync('r3.html',html);await pg.goto('file://'+process.cwd()+'/r3.html');await pg.waitForTimeout(1000);await pg.screenshot({path:'post_real2.png'});await b.close();})();

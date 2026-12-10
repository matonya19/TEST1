const {chromium}=require('playwright');const fs=require('fs');
const B='/tmp/claude-0/-home-user-TEST1/513f869e-9292-59bf-9428-803d9243f8db/scratchpad/build/node_modules/@fontsource/';
const css=['montserrat/cyrillic-800','montserrat/latin-800','montserrat/cyrillic-900','montserrat/latin-900'].map(s=>`@import url("${B}${s}.css");`).join('');
const d=f=>'data:image/png;base64,'+fs.readFileSync(f).toString('base64');
const html=`<!doctype html><meta charset=utf-8><style>${css}*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:Montserrat;background:#2f6bd8 url(${d('photo_bg.png')}) 0 0/1080px 1350px;color:#fff}
.logo{position:absolute;top:50px;right:60px}.logo img{height:52px}
.h{position:absolute;left:60px;top:110px;font:900 112px/1.0 Montserrat;letter-spacing:-3px;text-shadow:0 6px 30px rgba(0,20,100,.25)}
.pill{display:inline-block;padding:2px 24px;border-radius:26px;background:#ffd23c;color:#0d1b3d;text-shadow:none}
.big{position:absolute;left:50px;top:380px;font:900 230px/.9 Montserrat;letter-spacing:-11px;color:#ffd23c;text-shadow:0 14px 0 rgba(0,20,90,.28)}
.under{position:absolute;left:62px;top:600px;font:800 46px/1.2 Montserrat;text-shadow:0 4px 20px rgba(0,20,100,.35)}
.date{position:absolute;left:0;right:0;bottom:0;height:96px;text-align:center;font:800 42px/96px Montserrat;background:#0d1b3d}</style>
<div class=logo><img src="${d('logo_w.png')}"></div>
<div class=h>С другом<br>в <span class=pill>SHKOLA?</span></div>
<div class=big>−50%</div>
<div class=under>каждому на&nbsp;первый месяц обучения</div>
<div class=date>До 31 декабря включительно</div>`;
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1350}});
fs.writeFileSync('r.html',html);await pg.goto('file://'+process.cwd()+'/r.html');await pg.waitForTimeout(900);await pg.screenshot({path:'post_real.png'});await b.close();})();

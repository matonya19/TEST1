const {chromium}=require('playwright');const fs=require('fs');
const B='/tmp/claude-0/-home-user-TEST1/513f869e-9292-59bf-9428-803d9243f8db/scratchpad/build/node_modules/@fontsource/';
const css=['montserrat/cyrillic-800','montserrat/latin-800','montserrat/cyrillic-900','montserrat/latin-900','manrope/cyrillic-700','manrope/cyrillic-800'].map(s=>`@import url("${B}${s}.css");`).join('');
const d=f=>'data:image/png;base64,'+fs.readFileSync(f).toString('base64');
const base=`${css}*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:Montserrat}
.logo{position:absolute;top:50px;right:60px}.logo img{height:52px}
.h{position:absolute;left:60px;font:900 112px/1.0 Montserrat;letter-spacing:-3px}
.big{position:absolute;font:900 270px/.9 Montserrat;letter-spacing:-12px}
.under{position:absolute;left:60px;font:800 44px/1.2 Montserrat}
.date{position:absolute;left:0;right:0;bottom:0;height:96px;text-align:center;font:800 42px/96px Montserrat}
.st{position:absolute}.st img{display:block;width:100%;filter:drop-shadow(0 30px 30px rgba(0,0,0,.3))}
.blob{position:absolute;border-radius:50%}
.pill{display:inline-block;padding:2px 24px;border-radius:26px}`;
const V={
a:`<body style="background:linear-gradient(160deg,#2f6bd8,#1a3fae);color:#fff"><div class=blob style="width:760px;height:760px;background:rgba(255,255,255,.1);right:-260px;top:300px"></div><div class=blob style="width:520px;height:520px;background:rgba(255,210,60,.18);left:-200px;bottom:60px"></div>
<div class=logo><img src="${d('logo_w.png')}"></div>
<div class=h style="top:120px">С другом<br>в <span class=pill style="background:#ffd23c;color:#0d1b3d">SHKOLA?</span></div>
<div class=big style="left:40px;top:410px;color:#ffd23c;text-shadow:0 12px 0 rgba(0,0,0,.18)">−50%</div>
<div class=under style="top:700px;font-size:42px;color:#fff;width:440px">каждому на&nbsp;первый месяц обучения</div>
<div class=st style="right:0px;top:700px;width:560px"><img src="${d('duo_cut.png')}"></div>
<div class=date style="background:#0d1b3d;color:#fff">До 31 декабря включительно</div>`,
b:`<body style="background:#fff;background-image:linear-gradient(rgba(36,87,196,.08) 2px,transparent 2px),linear-gradient(90deg,rgba(36,87,196,.08) 2px,transparent 2px);background-size:60px 60px;color:#0d1b3d"><div class=blob style="width:700px;height:700px;background:#ffd23c;opacity:.5;left:-220px;top:700px"></div><div class=blob style="width:520px;height:520px;background:#9b7bff;opacity:.28;right:-160px;top:-120px"></div>
<div class=logo><img src="${d('logo.png')}"></div>
<div class=h style="top:120px;color:#0d1b3d">С другом<br>в <span class=pill style="background:#2f6bd8;color:#fff">SHKOLA?</span></div>
<div style="position:absolute;left:60px;top:410px;width:470px;height:330px;background:#e8591f;border-radius:70px;transform:rotate(-4deg);box-shadow:0 30px 60px rgba(13,27,61,.25);display:flex;align-items:center;justify-content:center;font:900 190px/1 Montserrat;letter-spacing:-8px;color:#fff">−50%</div>
<div class=under style="top:790px;font-size:42px;width:440px">каждому на&nbsp;первый месяц обучения</div>
<div class=st style="right:0px;top:760px;width:560px"><img src="${d('duo_cut.png')}"></div>
<div class=date style="background:#0d1b3d;color:#fff">До 31 декабря включительно</div>`,
c:`<body style="background:linear-gradient(160deg,#ff7a8a,#e9453a 55%,#b2305a);color:#fff"><div class=blob style="width:800px;height:800px;background:rgba(255,255,255,.12);left:-300px;top:500px"></div><div class=blob style="width:420px;height:420px;background:rgba(255,210,60,.3);right:-120px;top:-100px"></div>
<div class=logo><img src="${d('logo_w.png')}"></div>
<div class=h style="top:120px">С другом<br>в <span class=pill style="background:#fff;color:#e9453a">SHKOLA?</span></div>
<div style="position:absolute;left:50px;top:420px;width:560px;height:330px;border-radius:50%;background:#ffd23c;transform:rotate(-8deg);display:flex;align-items:center;justify-content:center;font:900 215px/1 Montserrat;letter-spacing:-9px;color:#0d1b3d;box-shadow:0 30px 60px rgba(60,10,40,.35)">−50%</div>
<div class=under style="top:790px;font-size:42px;width:460px">каждому на&nbsp;первый месяц обучения</div>
<div class=st style="right:-10px;top:800px;width:500px"><img src="${d('kids_cut.png')}"></div>
<div class=date style="background:#fff;color:#b2305a">До 31 декабря включительно</div>`};
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1350}});
for(const k in V){const p=process.cwd()+`/p${k}.html`;fs.writeFileSync(p,`<!doctype html><meta charset=utf-8><style>${base}</style>${V[k]}`);await pg.goto('file://'+p);await pg.waitForTimeout(800);await pg.screenshot({path:`post_${k}.png`});}
await b.close();})();

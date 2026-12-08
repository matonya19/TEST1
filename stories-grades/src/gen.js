const {chromium}=require('playwright');const fs=require('fs');
const B='/tmp/claude-0/-home-user-TEST1/513f869e-9292-59bf-9428-803d9243f8db/scratchpad/build/node_modules/@fontsource/manrope/';
const css=['cyrillic-500','cyrillic-700','cyrillic-800','latin-800'].map(s=>`@import url("${B}${s}.css");`).join('');
const d=f=>'data:image/png;base64,'+fs.readFileSync(f).toString('base64');
const logo=d('logo.png');
const base=`${css}*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Manrope;color:#0d1b3d;
background:#fff;background-image:linear-gradient(rgba(36,87,196,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(36,87,196,.07) 2px,transparent 2px);background-size:60px 60px}
.logo{position:absolute;top:100px;left:70px}.logo img{height:58px}
.blob{position:absolute;border-radius:50%}
.kick{position:absolute;left:70px;top:230px;font:800 38px Manrope;letter-spacing:1px;padding:12px 30px;border-radius:50px;background:#0d1b3d;color:#fff}
.sub{position:absolute;left:70px;top:330px;font:700 54px/1.2 Manrope;width:620px}
.num{position:absolute;right:50px;top:230px;width:330px;height:330px;border-radius:84px;display:flex;align-items:center;justify-content:center;font:800 260px/1 Manrope;box-shadow:0 30px 60px rgba(13,27,61,.22);transform:rotate(7deg)}
.card{position:absolute;left:80px;top:690px;width:920px;border-radius:44px;overflow:hidden;box-shadow:0 36px 70px rgba(13,27,61,.3);border:14px solid #fff;transform:rotate(-2.2deg)}
.card img{display:block;width:100%}
.tape{position:absolute;width:190px;height:58px;background:rgba(255,210,60,.85);transform:rotate(-8deg);left:420px;top:660px}
.cap{position:absolute;left:70px;right:70px;top:1400px;text-align:center;font:800 100px/1.05 Manrope;letter-spacing:-2px}
.cap2{position:absolute;left:70px;right:70px;top:1620px;text-align:center;font:700 48px/1.25 Manrope;color:#33425f}
.hl{padding:2px 24px;border-radius:24px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.pen{position:absolute;width:30px;height:230px;border-radius:14px;background:linear-gradient(#e9453a 0 24%,#fff 24% 40%,#ddd);transform:rotate(30deg);box-shadow:0 10px 20px rgba(0,0,0,.2)}`;
const C={5:['#ffd23c','#0d1b3d'],4:['#ff8a7a','#fff'],3:['#47dca0','#fff'],2:['#9b7bff','#fff']};
const blobs=(c)=>`<div class=blob style="width:700px;height:700px;background:${c};opacity:.35;left:-260px;top:1250px"></div><div class=blob style="width:520px;height:520px;background:${c};opacity:.25;right:-200px;top:-100px"></div>`;
const S={
1:`<body>${blobs(C[5][0])}<div class=logo><img src="${logo}"></div><div class=kick>ЖИЗНЕННО ДО СЛЁЗ</div><div class=sub>Мама, когда ребёнок получил…</div>
<div class=num style="background:${C[5][0]};color:${C[5][1]}">5</div><div class=card><img src="${d('meme1.png')}"></div><div class=tape></div>
<div class=cap>Знания —<br><span class=hl style="background:${C[5][0]}">сила!</span></div>`,
2:`<body>${blobs(C[4][0])}<div class=logo><img src="${logo}"></div><div class=kick>ЖИЗНЕННО ДО СЛЁЗ</div><div class=sub>Мама, когда ребёнок получил…</div>
<div class=num style="background:${C[4][0]};color:#fff">4</div><div class=card><img src="${d('meme2.png')}"></div><div class=tape></div>
<div class=cap>Ну, бывает,<br><span class=hl style="background:${C[4][0]};color:#fff">ошибся</span></div>`,
3:`<body>${blobs(C[3][0])}<div class=logo><img src="${logo}"></div><div class=kick>ЖИЗНЕННО ДО СЛЁЗ</div><div class=sub>Мама, когда ребёнок получил…</div>
<div class=num style="background:${C[3][0]};color:#fff">3</div><div class=card><img src="${d('meme3.png')}"></div><div class=tape></div>
<div class=cap>Зато <span class=hl style="background:${C[3][0]};color:#fff">не два!</span></div>`,
4:`<body>${blobs(C[2][0])}<div class=logo><img src="${logo}"></div><div class=kick>ЖИЗНЕННО ДО СЛЁЗ</div><div class=sub>Мама, когда ребёнок получил…</div>
<div class=num style="background:${C[2][0]};color:#fff">2</div><div class=card><img src="${d('meme4.png')}"></div><div class=tape></div>
<div class=cap style="top:1390px;font-size:92px">Оценки —<br><span class=hl style="background:${C[2][0]};color:#fff">не главное</span></div>
<div class=cap2 style="top:1700px">А если в школе учатся <b>без оценок</b>?</div>`,
5:`<body>${blobs('#2f6bd8')}<div class=logo><img src="${logo}"></div>
<div class=kick style="background:#2f6bd8">НОВОСТЬ ДЛЯ ДНЕВНИКА</div>
<div style="position:absolute;left:70px;right:70px;top:340px;font:800 128px/1.02 Manrope;letter-spacing:-3px">В <span class=hl style="background:#2f6bd8;color:#fff">SHKOLA</span><br>нет оценок</div>
<img src="${d('diary_cut.png')}" style="position:absolute;left:230px;top:820px;width:620px;filter:drop-shadow(0 34px 34px rgba(13,27,61,.28));transform:rotate(-4deg)">
<div class=cap2 style="top:1500px;left:90px;right:90px;font:800 52px/1.25 Manrope;color:#0d1b3d">Так что махинации с&nbsp;дневником <span class=hl style="background:#ffd23c">отменяются</span></div>`};
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
for(const k in S){const p=process.cwd()+`/s${k}.html`;fs.writeFileSync(p,`<!doctype html><meta charset=utf-8><style>${base}</style>${S[k]}`);await pg.goto('file://'+p);await pg.waitForTimeout(800);await pg.screenshot({path:`story${k}.png`});}
await b.close();})();

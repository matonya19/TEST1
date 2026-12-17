const {chromium}=require('playwright');const fs=require('fs');
const css=`@import url("node_modules/@fontsource/manrope/cyrillic-800.css");@import url("node_modules/@fontsource/manrope/latin-800.css");@import url("node_modules/@fontsource/manrope/cyrillic-600.css");
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Manrope;font-weight:800;color:#14234a;background:linear-gradient(180deg,#eef3ff,#d6e3ff)}
.dots{position:absolute;inset:0;background-image:radial-gradient(#bcd0f6 3px,transparent 3px);background-size:54px 54px;opacity:.75}
.logo{position:absolute;top:96px;left:0;right:0;text-align:center}.logo img{height:58px}
.st{position:absolute;mix-blend-mode:multiply;-webkit-mask-image:radial-gradient(closest-side,#000 80%,transparent 100%);mask-image:radial-gradient(closest-side,#000 80%,transparent 100%)}
.h{position:absolute;left:70px;right:70px;font-size:70px;line-height:1.22;color:#2457c4}
.p{position:absolute;left:70px;right:70px;font-size:42px;line-height:1.28;font-weight:600;color:#33456f}
.hl{background:#ffd23c;color:#10285c;padding:0 14px;border-radius:16px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.chip{position:absolute;left:50%;transform:translateX(-50%);background:#2457c4;color:#fff;font-size:36px;padding:14px 40px;border-radius:50px;box-shadow:0 8px 0 #183d8f;white-space:nowrap}
.lt{position:absolute;width:410px;border:10px solid #fff;border-radius:6px;box-shadow:0 22px 40px rgba(20,35,74,.28)}
.row{display:flex;align-items:center;gap:26px;background:#fff;border-radius:34px;padding:0 36px;height:118px;font-size:46px;box-shadow:0 8px 0 #c3d3f5}
.row i{width:60px;height:60px;border-radius:50%;background:#2457c4;flex:none;display:flex;align-items:center;justify-content:center}
.btn{position:absolute;left:90px;right:90px;height:120px;border-radius:60px;background:#2457c4;color:#fff;font-size:48px;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 0 #183d8f}
`;
const tick='<svg width=34 height=34 viewBox="0 0 34 34"><path d="M7 18 L14 25 L27 9" fill=none stroke=#fff stroke-width=5 stroke-linecap=round stroke-linejoin=round /></svg>';
const L=(n,x,y,r,z)=>`<img class=lt src=src/l${n}.png style="left:${x}px;top:${y}px;transform:rotate(${r}deg);z-index:${z}">`;
const S={
1:`<div class=dots></div><div class=logo><img src=src/logo.png></div>
<div class=h style="top:250px;font-size:84px;text-align:center">До Нового года осталось <span class=hl>совсем немного</span></div>
<img class=st src=src/tree.png style="width:820px;left:130px;top:620px">
<img class=st src=src/gift.png style="width:360px;left:40px;top:1060px;z-index:3">
<img class=st src=src/star.png style="width:300px;right:40px;top:1040px;z-index:3">
<div class=p style="top:1400px;text-align:center;font-size:48px;color:#14234a">Дети уже пишут письма Деду Морозу, а родители потихоньку превращаются <span class=hl style="white-space:nowrap">в его помощников</span></div>`,
2:`<div class=dots></div><div class=logo><img src=src/logo.png></div>
<div class=h style="top:250px;font-size:74px">Кажется, у Деда Мороза в этом году будут <span class=hl>непростые переговоры</span></div>
`,
3:`<div class=dots></div><div class=logo><img src=src/logo.png></div>
<div class=chip style="top:250px">ОПРОС</div>
<img class=st src=src/star.png style="width:360px;left:360px;top:320px">
<div class=h style="top:700px;font-size:60px;text-align:center;color:#14234a">А если бы вы могли загадать <span class=hl>одно желание</span>, связанное с учёбой вашего ребёнка, что бы это было?</div>`,
4:`<div class=dots></div><div class=logo><img src=src/logo.png></div>
<img class=st src=src/heart.png style="width:340px;left:370px;top:230px">
<div class=h style="top:580px;font-size:62px;text-align:center;color:#14234a">Некоторые желания можно исполнить, <span class=hl>не дожидаясь Нового года</span></div>
<div class=p style="top:900px;text-align:center;font-size:44px;color:#14234a">В SHKOLA дети учатся:</div>
<div style="position:absolute;left:70px;right:70px;top:990px;display:flex;flex-direction:column;gap:22px">
<div class=row><i>${tick}</i>в мини-группах до 8 человек</div>
<div class=row><i>${tick}</i>без оценок</div>
<div class=row><i>${tick}</i>без домашних заданий</div>
<div class=row><i>${tick}</i>без гонки за классом</div></div>`,
5:`<div class=dots></div><div class=logo><img src=src/logo.png></div>
<img class=st src=src/gift.png style="width:520px;left:280px;top:200px">
<div class=chip style="top:690px;font-size:34px">Новогодний подарок от SHKOLA</div>
<div style="position:absolute;left:0;right:0;top:760px;text-align:center;font-size:230px;line-height:1;color:#2457c4;letter-spacing:-6px">−50%</div>
<div class=p style="top:1010px;text-align:center;font-size:48px;color:#14234a;font-weight:800">на первый месяц обучения<br>в мини-группе <span class=hl>до 31 декабря</span></div>
<div class=p style="top:1250px;text-align:center;font-size:40px">Начните с трёх бесплатных учебных дней и познакомьтесь со школой</div>
<div class=btn style="top:1430px">Попробовать бесплатно</div>`
};
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});fs.mkdirSync('out',{recursive:true});
for(const k of Object.keys(S)){fs.writeFileSync('s.html',`<!doctype html><meta charset=utf-8><style>${css}</style><body>${S[k]}</body>`);
await pg.goto('file://'+process.cwd()+'/s.html');await pg.waitForTimeout(500);await pg.evaluate(()=>document.fonts.ready);
await pg.screenshot({path:`out/story_${k}.png`});}
await b.close()})();

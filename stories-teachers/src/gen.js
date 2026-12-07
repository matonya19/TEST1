const {chromium}=require('playwright');const fs=require('fs');
const B='/tmp/claude-0/-home-user-TEST1/513f869e-9292-59bf-9428-803d9243f8db/scratchpad/build/node_modules/@fontsource/manrope/';
const css=['cyrillic-500','cyrillic-700','cyrillic-800','latin-800'].map(s=>`@import url("${B}${s}.css");`).join('');
const smile=`<svg width="54" height="54" viewBox="0 0 24 24" style="vertical-align:-10px"><circle cx="12" cy="12" r="11" fill="#ffd23c"/><circle cx="8.5" cy="10" r="1.4" fill="#0d1b3d"/><circle cx="15.5" cy="10" r="1.4" fill="#0d1b3d"/><path d="M7 14c1.2 2.6 8.8 2.6 10 0" stroke="#0d1b3d" stroke-width="1.6" fill="none" stroke-linecap="round"/></svg>`;
const base=`${css}*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Manrope;color:#0d1b3d}
.logo{position:absolute;top:100px;left:0;right:0;text-align:center}.logo img{height:56px}
.tag{position:absolute;top:230px;left:70px;display:inline-block;background:#0d1b3d;color:#fff;font:800 40px Manrope;padding:14px 36px;border-radius:50px;letter-spacing:1px}
.h{position:absolute;left:70px;right:70px;font:800 92px/1.06 Manrope;letter-spacing:-2px}
.sub{position:absolute;left:70px;right:70px;font:700 50px/1.28 Manrope}
.st{position:absolute}.st img{display:block;width:100%;filter:drop-shadow(0 30px 32px rgba(0,0,0,.25))}
.q{position:absolute;background:#fff;border-radius:44px;padding:30px 42px;font:700 52px/1.22 Manrope;box-shadow:0 16px 44px rgba(0,0,0,.2)}
.q small{display:block;font:800 26px Manrope;color:#6b7a95;margin-bottom:8px;letter-spacing:1px}
.hl{background:#ffd23c;color:#0d1b3d;padding:0 14px;border-radius:14px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.bl{position:absolute;border-radius:50%;background:rgba(255,255,255,.16)}
.num{position:absolute;right:70px;top:240px;font:800 40px Manrope;opacity:.8}`;
const bg=(a,b)=>`<div style="position:absolute;inset:0;background:linear-gradient(165deg,${a},${b})"></div><div class=bl style="width:520px;height:520px;left:-160px;top:1150px"></div><div class=bl style="width:380px;height:380px;right:-120px;top:520px"></div>`;
const S={
1:`<body>${bg('#ffe066','#ffb61e')}<div class=logo><img src="logo.png"></div>
<div class=h style="top:260px;font-size:104px">Какие бывают <span class=hl style="background:#2457c4;color:#fff">учителя?</span></div>
<div class=st style="left:110px;top:640px;width:860px"><img src="many_cut.png"></div>
<div class=sub style="top:1530px;font-size:62px;line-height:1.25">Один и&nbsp;тот же учитель за&nbsp;45&nbsp;минут успевает побыть <b>почти всеми</b> ${smile}</div>`,
2:`<body>${bg('#4a8bff','#2457c4')}<div class=logo><img src="logo_w.png"></div><div class=tag style="background:#ffd23c;color:#0d1b3d">№2 · ТЕЛЕПАТ</div>
<div class=h style="top:340px;color:#fff;font-size:84px">Пишет на&nbsp;доске спиной к&nbsp;классу</div>
<div class=st style="left:130px;top:700px;width:820px"><img src="telepath_cut.png"></div>
<div class=q style="left:70px;top:1330px;right:190px"><small>УЧИТЕЛЬ</small>— Миша, самолётик убери.</div>
<div class=sub style="top:1590px;color:#fff;font-size:44px">Миша всё ещё держит в&nbsp;руках обычный лист. Но&nbsp;планы были именно такие.</div>`,
3:`<body>${bg('#47dca0','#17a974')}<div class=logo><img src="logo_w.png"></div><div class=tag>№3 · МАТЕМАТИК</div>
<div class=h style="top:340px;color:#fff;font-size:84px">Математик в&nbsp;любой ситуации</div>
<div class=st style="left:230px;top:660px;width:600px"><img src="math_cut.png"></div>
<div class=q style="left:60px;top:1250px;right:230px;font-size:46px"><small>УЧЕНИК</small>— У нас до звонка всего три минуты!</div>
<div class=q style="left:200px;top:1480px;right:60px;font-size:46px;background:#ffd23c"><small>УЧИТЕЛЬ</small>— Отлично. Первую задачу мы решили за минуту. Значит, успеем ещё сколько?</div>
<div class=sub style="top:1790px;color:#fff;font-size:38px;text-align:center;left:0;right:0">И ты уже решаешь вторую</div>`,
4:`<body>${bg('#ff9a7a','#e9453a')}<div class=logo><img src="logo_w.png"></div><div class=tag>№4 · С ИСТОРИЕЙ</div>
<div class=h style="top:340px;color:#fff;font-size:84px">Человек с&nbsp;историей</div>
<div class=st style="left:240px;top:560px;width:600px"><img src="story_cut.png"></div>
<div class=q style="left:60px;top:1230px;right:60px;font-size:46px"><small>УЧИТЕЛЬ</small>— Так, вообще это не&nbsp;по&nbsp;теме, но&nbsp;когда я&nbsp;сам учился в&nbsp;школе…</div>
<div class=sub style="top:1600px;color:#fff;font-size:44px">Даже на&nbsp;последней парте кто-то отложил ручку, чтобы лучше слышать</div>`,
5:`<body>${bg('#9b7bff','#5b3fd6')}<div class=logo><img src="logo_w.png"></div><div class=tag style="background:#ffd23c;color:#0d1b3d">№5 · ОНЛАЙН</div>
<div class=h style="top:340px;color:#fff;font-size:74px;white-space:nowrap">Учитель <span class=hl>онлайн-школы</span></div>
<div class=st style="left:260px;top:520px;width:600px"><img src="online_cut.png"></div>
<div class=q style="left:60px;top:1190px;right:200px;font-size:44px"><small>УЧИТЕЛЬ</small>— Кажется, у&nbsp;нас на&nbsp;уроке новенький. Представишь его?</div>
<div class=q style="left:300px;top:1400px;right:60px;font-size:46px;background:#ffd23c"><small>СОНЯ</small>— Это Барсик.</div>
<div class=q style="left:60px;top:1560px;right:100px;font-size:42px"><small>УЧИТЕЛЬ</small>— Очень приятно, Барсик. А&nbsp;теперь верни Соне клавиатуру ${smile.replace('width="54" height="54"','width="44" height="44"')}</div>`};
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
for(const k in S){const p=process.cwd()+`/s${k}.html`;fs.writeFileSync(p,`<!doctype html><meta charset=utf-8><style>${base}</style>${S[k]}`);await pg.goto('file://'+p);await pg.waitForTimeout(800);await pg.screenshot({path:`story${k}.png`});}
await b.close();})();

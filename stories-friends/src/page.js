const B='/tmp/claude-0/-home-user-TEST1/513f869e-9292-59bf-9428-803d9243f8db/scratchpad/build/node_modules/@fontsource/manrope/';
const css=['cyrillic-500','cyrillic-700','cyrillic-800','latin-500','latin-700','latin-800'].map(s=>`@import url("${B}${s}.css");`).join('');
const base=`${css}*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Manrope;color:#0d1b3d}
.logo{position:absolute;top:96px;left:0;right:0;text-align:center}.logo img{height:54px}
.abs{position:absolute}
.hl{background:#ffd23c;color:#0d1b3d;padding:0 14px;border-radius:14px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.q{position:absolute;background:#fff;border-radius:40px;padding:30px 40px;font:700 52px/1.22 Manrope;box-shadow:0 16px 44px rgba(0,0,0,.2)}
.bub{position:absolute;background:#fff;border-radius:44px;padding:26px 38px;font:700 52px/1.2 Manrope;box-shadow:0 16px 44px rgba(0,0,0,.22)}
.bub small{display:block;font:700 26px Manrope;color:#6b7a95;margin-bottom:6px;letter-spacing:.5px}
.sh img{display:block;width:100%;filter:drop-shadow(0 26px 30px rgba(0,0,0,.25))}
@keyframes up{from{opacity:0;transform:translateY(90px) scale(.96)}to{opacity:1;transform:none}}
@keyframes pop{0%{opacity:0;transform:scale(.3) rotate(-12deg)}60%{opacity:1;transform:scale(1.12) rotate(4deg)}100%{opacity:1;transform:scale(1) rotate(0)}}
@keyframes fl{0%,100%{translate:0 0;rotate:-2deg}50%{translate:0 -22px;rotate:2deg}}
@keyframes slideL{from{opacity:0;transform:translateX(-300px)}to{opacity:1;transform:none}}
@keyframes slideR{from{opacity:0;transform:translateX(300px)}to{opacity:1;transform:none}}
@keyframes peek{0%{opacity:0;transform:translateY(420px)}55%{opacity:1;transform:translateY(-30px)}100%{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes blob{0%,100%{transform:translate(0,0) scale(1)}50%{transform:translate(40px,-50px) scale(1.08)}}
@keyframes typing{0%,100%{opacity:.3}50%{opacity:1}}
.u{animation:up .7s cubic-bezier(.2,.8,.2,1) both}.p{animation:pop .75s cubic-bezier(.2,.9,.3,1.2) both}.sl{animation:slideL .7s cubic-bezier(.2,.8,.2,1) both}.sr{animation:slideR .7s cubic-bezier(.2,.8,.2,1) both}
.fl{animation:fl 3.6s ease-in-out infinite}
.bl{position:absolute;border-radius:50%;background:rgba(255,255,255,.16);animation:blob 6s ease-in-out infinite}
.chip{display:inline-block;background:#fff;color:#0d1b3d;font:800 34px Manrope;padding:14px 32px;border-radius:50px;box-shadow:0 10px 26px rgba(0,0,0,.18)}
.big{font:800 70px/1.1 Manrope;letter-spacing:-1.5px}
`;
const d=t=>`animation-delay:${t}s`;
const bgs=(c1,c2)=>`<div class=abs style="inset:0;background:linear-gradient(165deg,${c1},${c2})"></div><div class=bl style="width:520px;height:520px;left:-160px;top:1100px"></div><div class=bl style="width:380px;height:380px;right:-120px;top:420px;animation-delay:-2s"></div>`;
const heart=`<svg width="64" height="58" viewBox="0 0 24 22" style="vertical-align:-8px"><path d="M12 21C5 15 1 11.5 1 7a5 5 0 0 1 9-3l2 2.2L14 4a5 5 0 0 1 9 3c0 4.500-4 8-11 14z" fill="#ff8a3d"/></svg>`;
const S={
1:`${bgs('#ffe066','#ffb61e')}<div class="logo u"><img src="logo.png"></div>
<div class="abs u" style="left:70px;right:70px;top:230px;${d(.3)}"><div class=big style="font-size:86px;line-height:1.08">Родители, помните, с&nbsp;чего началась ваша <span class=hl style="background:#2457c4;color:#fff">школьная дружба?</span></div></div>
<div class="q sl" style="left:70px;top:820px;right:150px;font-size:56px;${d(1.4)}">Вас посадили за&nbsp;одну парту?</div>
<div class="q sr" style="left:200px;top:1060px;right:70px;font-size:56px;${d(2.4)}">Вместе шли домой?</div>
<div class="q sl" style="left:70px;top:1270px;right:70px;font-size:56px;${d(3.4)}">Или однажды выяснилось, что вы&nbsp;оба обожаете одну и&nbsp;ту&nbsp;же игру?</div>
<div class="abs p" style="right:50px;top:1560px;width:250px;${d(4.4)}"><div class="sh fl"><img src="kids_cut.png"></div></div>`,
2:`${bgs('#4a8bff','#2457c4')}<div class="logo u"><img src="logo_w.png"></div>
<div class="abs u" style="left:70px;right:70px;top:250px;color:#fff;${d(.3)}"><div class=big style="font-size:76px;line-height:1.1">А&nbsp;как это бывает в&nbsp;онлайн-школе?</div><div style="font:600 46px/1.3 Manrope;margin-top:20px;opacity:1">Представьте: идёт урок, и&nbsp;вдруг в&nbsp;кадр к&nbsp;кому-то забирается кот</div></div>
<div class="abs p" style="left:350px;top:660px;width:380px;${d(1.4)}"><div class="sh"><img src="cat_cut.png" style="animation:peek 1s cubic-bezier(.2,.9,.3,1.1) 1.4s both"></div></div>
<div class="bub sl" style="left:50px;top:1000px;right:200px;font-size:54px;${d(2.8)}"><small>ОДНОКЛАССНИК</small>Ой, а&nbsp;как его зовут?</div>
<div class="bub sr" style="left:260px;top:1190px;right:50px;font-size:54px;background:#ffd23c;${d(3.8)}"><small>ХОЗЯЙКА КОТА</small>Персик.</div>
<div class="bub sl" style="left:50px;top:1370px;right:50px;font-size:54px;${d(4.8)}"><small>ОДНОКЛАССНИК</small>У&nbsp;меня тоже рыжий! Хочешь, после урока покажу?</div>`,
3:`${bgs('#47dca0','#17a974')}<div class="logo u"><img src="logo_w.png"></div>
<div class="abs u" style="left:70px;right:70px;top:250px;color:#fff;${d(.3)}"><div class=big style="font-size:84px;line-height:1.08">На следующий день в&nbsp;чате:</div></div>
<div class="abs u" style="left:60px;right:60px;top:500px;background:#fff;border-radius:52px;padding:44px 38px 40px;box-shadow:0 26px 60px rgba(0,0,0,.25);${d(.8)}">
 <div style="display:flex;align-items:center;gap:16px;margin-bottom:28px;padding-bottom:22px;border-bottom:3px solid #eef3f8"><div style="width:62px;height:62px;border-radius:50%;background:#2f6bd8;color:#fff;font:800 30px/62px Manrope;text-align:center">М</div><div style="font:800 40px Manrope">Математика, 5 класс</div></div>
 <div class="bub sl" style="position:relative;display:inline-block;background:#eaf1ff;box-shadow:none;${d(1.6)}">Ты сегодня на&nbsp;математике будешь?</div>
 <div style="text-align:right;margin-top:22px"><div class="bub sr" style="position:relative;display:inline-block;background:#2f6bd8;color:#fff;box-shadow:none;${d(3)}">Ага. А&nbsp;что?</div></div>
 <div style="margin-top:22px"><div class="bub sl" style="position:relative;display:inline-block;background:#eaf1ff;box-shadow:none;${d(4.4)}">Да так. Заходи пораньше :)</div></div>
</div>
<div class="abs u" style="left:70px;right:70px;top:1260px;color:#fff;font:700 52px/1.28 Manrope;${d(5.4)}">Вчера они знали друг друга только по&nbsp;именам. А&nbsp;сегодня уже хочется зайти на&nbsp;урок на&nbsp;пять минут раньше, чтобы успеть поболтать</div>
<div class="abs p" style="right:60px;top:1620px;width:190px;${d(6.4)}"><div class="sh fl"><img src="heart_c.png"></div></div>`,
4:`${bgs('#9b7bff','#5b3fd6')}<div class="logo u"><img src="logo_w.png"></div>
<div class="abs u" style="left:70px;right:70px;top:250px;color:#fff;${d(.3)}"><div class=big style="font-size:70px;line-height:1.1">А&nbsp;если у&nbsp;вашего ребёнка уже есть друг, с&nbsp;которым хочется учиться вместе, приглашайте его в&nbsp;<span class=hl>SHKOLA</span> ${heart}</div></div>
<div class="abs p" style="left:150px;top:760px;width:720px;${d(1.8)}"><div class="sh fl"><img src="duo_cut.png"></div></div>
<div class="abs p" style="right:30px;top:830px;background:#ffd23c;color:#0d1b3d;border-radius:50%;width:300px;height:300px;text-align:center;font:800 100px/300px Manrope;box-shadow:0 20px 50px rgba(0,0,0,.3);transform-origin:center;rotate:8deg;letter-spacing:-3px;${d(2.8)}">−50%</div>
<div class="abs u" style="left:70px;right:70px;top:1340px;color:#fff;font:700 50px/1.28 Manrope;${d(3.8)}">Приходите с&nbsp;другом — и&nbsp;каждый из&nbsp;вас получит скидку 50% на&nbsp;первый месяц обучения</div>
<div class="abs u" style="left:70px;right:70px;top:1600px;${d(5)}"><span class=chip style="font-size:42px;padding:22px 46px">Напишите в&nbsp;директ «С&nbsp;ДРУГОМ»</span></div>`};
module.exports={base,S};

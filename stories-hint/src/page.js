const B=process.cwd()+'/node_modules/@fontsource/manrope/';
const css=['cyrillic-500','cyrillic-700','cyrillic-800','latin-500','latin-700','latin-800'].map(s=>`@import url("${B}${s}.css");`).join('');
const base=`${css}*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Manrope;color:#0d1b3d}
.logo{position:absolute;top:96px;left:0;right:0;text-align:center}.logo img{height:54px}
.abs{position:absolute}
.hl{background:#ffd23c;color:#0d1b3d;padding:0 14px;border-radius:14px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.big{font:800 84px/1.08 Manrope;letter-spacing:-1.5px}
.q{position:absolute;background:#fff;border-radius:44px;padding:30px 42px;font:700 54px/1.2 Manrope;box-shadow:0 16px 44px rgba(0,0,0,.22)}
.q small{display:block;font:800 26px Manrope;color:#6b7a95;margin-bottom:8px;letter-spacing:1px}
.card{position:absolute;left:70px;right:70px;background:#fff;border-radius:44px;padding:44px 50px;box-shadow:0 22px 56px rgba(0,0,0,.22)}
.sh img{display:block;width:100%;filter:drop-shadow(0 26px 30px rgba(0,0,0,.25))}
@keyframes up{from{opacity:0;transform:translateY(90px) scale(.96)}to{opacity:1;transform:none}}
@keyframes pop{0%{opacity:0;transform:scale(.3) rotate(-12deg)}60%{opacity:1;transform:scale(1.12) rotate(4deg)}100%{opacity:1;transform:scale(1) rotate(0)}}
@keyframes fl{0%,100%{translate:0 0;rotate:-2deg}50%{translate:0 -22px;rotate:2deg}}
@keyframes slideL{from{opacity:0;transform:translateX(-300px)}to{opacity:1;transform:none}}
@keyframes slideR{from{opacity:0;transform:translateX(300px)}to{opacity:1;transform:none}}
@keyframes blob{0%,100%{transform:translate(0,0) scale(1)}50%{transform:translate(40px,-50px) scale(1.08)}}
.u{animation:up .7s cubic-bezier(.2,.8,.2,1) both}.p{animation:pop .75s cubic-bezier(.2,.9,.3,1.2) both}.sl{animation:slideL .7s cubic-bezier(.2,.8,.2,1) both}.sr{animation:slideR .7s cubic-bezier(.2,.8,.2,1) both}
.fl{animation:fl 3.6s ease-in-out infinite}
.bl{position:absolute;border-radius:50%;background:rgba(255,255,255,.16);animation:blob 6s ease-in-out infinite}
.chip{display:inline-block;background:#fff;color:#0d1b3d;font:800 40px Manrope;padding:18px 40px;border-radius:50px;box-shadow:0 10px 26px rgba(0,0,0,.18)}
.op{position:absolute;display:flex;align-items:center;gap:18px;font:800 40px Manrope}
`;
const d=t=>`animation-delay:${t}s`;
const bgs=(c1,c2)=>`<div class=abs style="inset:0;background:linear-gradient(165deg,${c1},${c2})"></div><div class=bl style="width:520px;height:520px;left:-160px;top:1100px"></div><div class=bl style="width:380px;height:380px;right:-120px;top:420px;animation-delay:-2s"></div>`;
const S={
1:`${bgs('#ffe27a','#ffa927')}<div class="logo u"><img src="logo.png"></div>
<div class="abs u" style="left:70px;right:70px;top:250px;${d(.3)}"><div class=big style="font-size:92px">Уже <span class=hl style="background:#2457c4;color:#fff">20 минут</span> над одной задачей</div></div>
<div class="abs p" style="left:100px;top:560px;width:720px;${d(1.4)}"><div class="sh fl"><img src="parent_cut.png"></div></div>
<div class="q sr" style="left:180px;top:1290px;right:60px;${d(2.8)};font-size:50px"><small>РЕБЁНОК</small>«Мам, просто скажи: тут плюс или умножить?» <span class=hl>Дальше я сам</span></div>`,
2:`${bgs('#4a8bff','#1f4fc0')}<div class="logo u"><img src="logo_w.png"></div>
<div class="abs u" style="left:70px;right:70px;top:240px;color:#fff;${d(.3)}"><div style="font:800 34px Manrope;opacity:.9;letter-spacing:2px;margin-bottom:14px">ОПРОС</div><div class=big style="font-size:80px;line-height:1.1">В&nbsp;7 коробках по&nbsp;8 карандашей. <span class=hl>Сколько всего?</span></div></div>
<div class="abs p" style="left:340px;top:620px;width:400px;${d(1.2)}"><div class="sh fl"><img src="pencils_cut.png"></div></div>
<div class="q sl" style="left:60px;top:1060px;right:300px;${d(2.4)};background:#fff"><small>САША</small>«7 плюс 8?»</div>
<div class="q sr" style="left:210px;top:1250px;right:60px;${d(3.6)};background:#ffd23c;font-size:48px"><small>МИША</small>«7 умножить на&nbsp;8… Забыл, сколько»</div>
<div class="abs u" style="left:70px;right:70px;top:1500px;color:#fff;font:800 54px/1.2 Manrope;text-align:center;${d(5)}">Кто верно выбрал действие?</div>`,
3:`${bgs('#47dca0','#119a69')}<div class="logo u"><img src="logo_w.png"></div>
<div class="abs u" style="left:70px;right:70px;top:240px;color:#fff;${d(.3)}"><div style="font:800 34px Manrope;opacity:.9;letter-spacing:2px;margin-bottom:14px">ОТВЕТ</div><div class=big style="font-size:112px">Миша.</div></div>
<div class="abs p" style="left:70px;top:620px;width:470px;${d(1.0)}"><div class="sh fl"><img src="boys_cut.png"></div></div>
<div class="card u" style="top:1050px;${d(1.8)};padding:34px 44px"><div style="font:700 36px Manrope;color:#6b7a95;margin-bottom:10px">Мише можно подсказать:</div><div style="font:800 54px/1.2 Manrope">«7&nbsp;×&nbsp;7&nbsp;—&nbsp;это 49. А&nbsp;если прибавить ещё 7?»</div></div>
<div class="card u" style="top:1400px;${d(3.4)};padding:34px 44px;background:#ffd23c"><div style="font:700 36px Manrope;opacity:.7;margin-bottom:10px">А&nbsp;Саше предложите</div><div style="font:800 54px/1.2 Manrope">нарисовать коробки. Так он увидит, почему восьмёрку берём семь раз</div></div>
<div class="abs p" style="right:40px;top:560px;width:380px;${d(2.4)}"><div class="sh fl"><img src="draw_cut.png"></div></div>`,
4:`${bgs('#9b7bff','#4b32c9')}<div class="logo u"><img src="logo_w.png"></div>
<div class="abs u" style="left:70px;right:70px;top:240px;color:#fff;${d(.3)}"><div class=big style="font-size:82px;line-height:1.1">Попросил подсказку? Спросите: <span class=hl>«С чего бы ты начал?»</span></div></div>
<div class="abs p" style="left:120px;top:620px;width:640px;${d(1.4)}"><div class="sh fl"><img src="ask_cut.png"></div></div>
<div class="abs u" style="left:70px;right:70px;top:1290px;color:#fff;font:800 50px/1.28 Manrope;${d(2.6)}">По ответу легче понять, где он застрял</div>
<div class="card u" style="top:1520px;${d(4)};padding:30px 40px"><div style="font:800 40px/1.25 Manrope">А если класс уже ушёл вперёд? <span style="color:#4b32c9">В рилсе:</span> как в SHKOLA выясняют, что повторить, чтобы догнать класс</div></div>`};
module.exports={base,S};

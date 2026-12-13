const {chromium}=require('playwright');const fs=require('fs');
const css=`@import url("node_modules/@fontsource/manrope/cyrillic-800.css");@import url("node_modules/@fontsource/manrope/cyrillic-600.css");@import url("node_modules/@fontsource/manrope/latin-800.css");
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Manrope;font-weight:800;color:#1b2a4e;background:linear-gradient(180deg,#eef3ff,#d9e5ff)}
.dots{position:absolute;inset:0;background-image:radial-gradient(#bcd0f6 3px,transparent 3px);background-size:54px 54px;opacity:.75}
.logo{position:absolute;top:96px;left:0;right:0;text-align:center}.logo img{height:58px}
.chip{position:absolute;top:240px;left:50%;transform:translateX(-50%);background:#2457c4;color:#fff;font-size:38px;padding:16px 44px;border-radius:50px;box-shadow:0 8px 0 #183d8f;white-space:nowrap}
.chip b{color:#ffd23c}
.st{position:absolute;left:50%;transform:translateX(-50%);mix-blend-mode:multiply;-webkit-mask-image:radial-gradient(closest-side,#000 80%,transparent 100%);mask-image:radial-gradient(closest-side,#000 80%,transparent 100%)}
.t1{position:absolute;left:70px;right:70px;text-align:center;font-size:48px;line-height:1.25;color:#3a4d7d;font-weight:600}
.t2{position:absolute;left:70px;right:70px;text-align:center;font-size:72px;line-height:1.18}
.hl{background:#ffd23c;color:#10285c;padding:0 16px;border-radius:18px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.plate{position:absolute;left:70px;right:70px;background:#2457c4;color:#fff;border-radius:44px;padding:40px 44px;text-align:center;box-shadow:0 14px 0 #183d8f}
.ghost{position:absolute;left:90px;right:90px;border:5px dashed #a9bde8;border-radius:50px;display:none}
`;
const logo='<div class=logo><img src=logo.png></div>';
const bg='<div class=dots></div>';
const Q=(n,img,w,y,l1,l2)=>`${bg}${logo}<div class=chip>ВОПРОС <b>${n}</b> из 6</div><img class=st src=${img} style="width:${w}px;top:${y}px"><div class=t1 style="top:880px;font-size:52px;color:#1b2a4e">${l1}</div><div class=t2 style="top:1030px">${l2}</div>`;
const S={
1:`${bg}${logo}<div class=chip style="top:250px">Проверьте себя</div><div class=t2 style="top:390px;font-size:92px;line-height:1.1;color:#2457c4">А ВЫ БЫ СЕЙЧАС СДАЛИ <span class=hl>ОГЭ</span> ПО РУССКОМУ?</div><img class=st src=exam.png style="width:760px;top:640px"><div class=t1 style="top:1290px;color:#1b2a4e">Давайте проверим, кто в семье грамотнее — <b style="font-weight:800">вы или ваш ребёнок?</b></div><div class=plate style="top:1480px;padding:30px;font-size:46px">Всего <span style="color:#ffd23c">6 вопросов</span>. Чур, не гуглить!</div>`,
2:Q(1,'oranges.png',640,290,'Вы пришли на рынок.<br>И попросили продавца взвесить','килограмм… '),
3:Q(2,'socks.png',640,290,'Собираете ребёнка в школу.<br>Но опять не можете найти пару…',''),
4:Q(3,'money.png',680,290,'А теперь немного сложнее.<br>Вы вышли из магазина с…',''),
5:Q(4,'apples.png',720,290,'Решили испечь пирог.<br>Но дома не оказалось…',''),
6:Q(5,'shoes.png',660,290,'А здесь придётся задуматься.<br>Мама купила дочке несколько пар…',''),
7:Q(6,'girls.png',600,280,'<span class=hl style="font-size:64px;padding:2px 24px">Финальный босс!</span><br>Мы встретились с…',''),
};
// tune texts
S[2]=S[2].replace('килограмм… </div>','<span class=hl>килограмм…</span></div>');
const A=['Килограмм <b>апельсинов</b>','Пара <b>носков</b>','С <b>пятьюстами</b> рублями','Нет <b>яблок</b>','Несколько пар <b>туфель</b>','С <b>обеими</b> подругами'];
S[8]=`${bg}${logo}<div class=chip style="top:230px;font-size:46px;padding:18px 54px">СВЕРЯЕМ ОТВЕТЫ</div>
<div style="position:absolute;left:60px;right:60px;top:350px;background:#fff;border-radius:44px;padding:20px 34px;box-shadow:0 12px 0 #c3d3f5">${A.map((a,i)=>`<div style="display:flex;align-items:center;gap:22px;height:86px;font-size:40px;${i?'border-top:3px solid #e6eefc':''}"><span style="width:46px;height:46px;border-radius:50%;background:#e3ebff;color:#2457c4;font-size:26px;display:flex;align-items:center;justify-content:center;flex:none">${i+1}</span><span style="flex:1;font-weight:600">${a.replace(/<b>(.*?)<\/b>/,'<span class=hl style="font-weight:800">$1</span>')}</span><svg width=46 height=46 viewBox="0 0 46 46"><circle cx=23 cy=23 r=23 fill=#1fb26b /><path d="M12 24 L20 32 L35 14" fill=none stroke=#fff stroke-width=6 stroke-linecap=round stroke-linejoin=round /></svg></div>`).join('')}</div>
<div class=t2 style="top:950px;font-size:56px;color:#2457c4;line-height:1.2">Сколько правильных<br>ответов у вас?</div>`;
S[9]=`${bg}${logo}<img class=st src=eyes.png style="width:700px;top:150px"><div class=t2 style="top:760px;font-size:84px;line-height:1.1;color:#2457c4">А ведь это только <span class=hl>разминка!</span></div><div class=t1 style="top:1060px;font-size:46px;color:#1b2a4e">В новом рилсе собрали ещё несколько слов, в которых легко ошибиться даже взрослым.</div><div class=plate style="top:1330px;padding:30px;font-size:42px;line-height:1.25">Проверьте себя и отправьте тому, кто всегда исправляет вашу речь</div>`;
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
fs.mkdirSync('out',{recursive:true});
for(const k of Object.keys(S)){fs.writeFileSync('s.html',`<!doctype html><meta charset=utf-8><style>${css}</style><body>${S[k]}</body>`);
await pg.goto('file://'+process.cwd()+'/s.html');await pg.waitForTimeout(500);await pg.evaluate(()=>document.fonts.ready);
await pg.screenshot({path:`out/story_${k}.png`});}
await b.close()})();

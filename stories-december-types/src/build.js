const {chromium}=require('playwright');const fs=require('fs');
const E=JSON.parse(fs.readFileSync('edges.json'));
const D=[
['sc','','10 ТИПОВ ШКОЛЬНИКОВ<br>В ДЕКАБРЕ','Ваш ребёнок — какой по счёту?',''],
['s1',1,'НОВОГОДНИЙ ДЕКОРАТОР','«Мам, нам завтра нужна поделка из шишек, веточек и натурального мха».','На часах 22:47.'],
['s2',2,'ВНЕЗАПНЫЙ ТЕАТРАЛ','«Мам, я забыл сказать. Завтра у нас спектакль. Я — ёлка».','Костюм нужно сделать самим.'],
['s3',3,'УЖЕ НА КАНИКУЛАХ','«Мам, а обязательно до конца декабря учиться? Мы же в январе всё равно продолжим».',''],
['s4',4,'ТАЙНЫЙ САНТА','«Мам, мне выпал мальчик, с которым я вообще не общаюсь. Что он любит?»','Мама, конечно же, знает.'],
['s5',5,'ПЕРЕГОВОРЩИК','«Мам, а можно я сегодня останусь дома? Там всё равно будут смотреть мультики. Я и дома могу».',''],
['s6',6,'СПАСАТЕЛЬ ЧЕТВЕРТИ','«А можно я сегодня отвечу за весь октябрь и ноябрь?»','До конца четверти два дня.'],
['s7',7,'РЕЖИМ ЭНЕРГОСБЕРЕЖЕНИЯ','«Мам, я уже одеваюсь!»','Сказала она, переворачиваясь на другой бок.'],
['s8',8,'ОТЛИЧНИЦА ДО ПОСЛЕДНЕГО','«А вы точно ничего не задали на каникулы?»','Весь класс мысленно просит её замолчать.'],
['s9',9,'КАЛЕНДАРНЫЙ ЭКСПЕРТ','«До каникул семь дней. Минус два выходных. Сегодня уже не считаем. В пятницу праздник. Короче, три дня!»',''],
['s10',10,'АГЕНТ ДЕДА МОРОЗА','«Мам, а если я сейчас начну хорошо себя вести, информация успеет дойти до Деда Мороза?»',''],
['sf','','А КАКОЙ ТИП<br>У ВАС ДОМА?','Есть ещё одиннадцатый — родитель, который ждёт каникул больше ребёнка.','Кто здесь одиннадцатый?']];
const css=`@import url("node_modules/@fontsource/manrope/cyrillic-800.css");@import url("node_modules/@fontsource/manrope/latin-800.css");@import url("node_modules/@fontsource/manrope/cyrillic-600.css");@import url("node_modules/@fontsource/manrope/cyrillic-500.css");
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Manrope;font-weight:800;background:linear-gradient(180deg,#2f6bd8,#1f4fb8);color:#fff}
.dots{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.13) 3px,transparent 3px);background-size:54px 54px}
.logo{position:absolute;top:92px;left:0;right:0;text-align:center}.logo img{height:60px}
.ph{position:absolute;left:40px;width:1000px;border-radius:52px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.35)}
.ph img{display:block;width:1000px}
.wrap{position:absolute;left:40px;right:40px;top:1118px}.title{position:relative;min-height:116px;padding-top:22px!important;padding-bottom:22px!important;border-radius:44px 44px 0 0;background:#fff;color:#2457c4;display:flex;align-items:center;gap:24px;padding:0 36px}
.num{width:76px;height:76px;border-radius:50%;background:#ffd23c;color:#10285c;font-size:42px;display:flex;align-items:center;justify-content:center;flex:none}
.title .t{font-size:52px;line-height:1.05;flex:1;text-align:center}
.card{position:relative;border-radius:0 0 44px 44px;background:#fff;color:#14234a;padding:8px 44px 40px;text-align:center}
.card .q{font-size:54px;line-height:1.2}.card .s{font-size:44px;line-height:1.2;font-weight:600;font-style:italic;color:#2457c4;margin-top:16px}
.cv .title{background:#2457c4;color:#fff;border-radius:44px 44px 0 0;justify-content:center}
`;
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});fs.mkdirSync('out',{recursive:true});
for(let i=0;i<D.length;i++){const [k,n,t,q,s]=D[i];const crop=E[k]-6;const h=Math.round(crop*1000/1080);
const dy=(k==='sc')?120:0;const top=1110-h+dy;
const hasNum=n!=='';
const html=`<div class=dots></div><div class=logo><img src=logo_w.png></div>
<div class=ph style="top:${top}px;height:${h}px"><img src=src/${k}.jpg></div>
<div class=wrap style="top:${1118+dy}px"><div class=title style="${hasNum?'':'justify-content:center;background:#2457c4;color:#fff'}">${hasNum?`<div class=num>${n}</div>`:''}<div class=t style="${hasNum?'':'font-size:64px;line-height:1.08'}">${t}</div></div>
<div class=card id=cd><div class=q style="${hasNum?'':'font-weight:800;color:#2457c4'}${k==='sf'?';font-size:48px':''}">${q}</div>${s?`<div class=s>${s}</div>`:''}</div></div>`;
fs.writeFileSync('s.html',`<!doctype html><meta charset=utf-8><style>${css}</style><body>${html}</body>`);
await pg.goto('file://'+process.cwd()+'/s.html');await pg.waitForTimeout(400);await pg.evaluate(()=>document.fonts.ready);
const bb=await pg.evaluate(()=>{const c=document.getElementById('cd').getBoundingClientRect();return c.bottom});
console.log(k,'card bottom',Math.round(bb));
await pg.screenshot({path:`out/story_${String(i+1).padStart(2,'0')}.png`});}
await b.close()})();

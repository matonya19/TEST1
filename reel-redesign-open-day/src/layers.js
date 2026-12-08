const {chromium}=require('playwright');const fs=require('fs');
const B='/tmp/claude-0/-home-user-TEST1/513f869e-9292-59bf-9428-803d9243f8db/scratchpad/build/node_modules/@fontsource/manrope/';
const css=['cyrillic-500','cyrillic-700','cyrillic-800','latin-800'].map(s=>`@import url("${B}${s}.css");`).join('');
const TOTAL=34.73;
const scenes=[
 {s:0,e:6.5,bg:['#ffe27a','#ffb02e'],ink:'#0d1b3d',acc:'#2457c4',h:['Если ребёнку','<b>слишком легко?</b>'],role:'Вопрос родителя на дне открытых дверей',img:'lost_cut.png',logo:'logo.png',sub:'#0d1b3d',subhl:'#ffd23c'},
 {s:6.5,e:23.2,bg:['#4a8bff','#1f4fc0'],ink:'#fff',acc:'#ffd23c',h:['Задания сложнее.','<b>Олимпиадный уровень</b>'],role:'Заместитель директора по учебной части',img:'trophy_cut.png',logo:'logo_w.png',sub:'#1f4fc0',subhl:'#ffd23c'},
 {s:23.2,e:TOTAL,bg:['#8f72ff','#4b32c9'],ink:'#fff',acc:'#ffd23c',h:['Программу закончил','<b>раньше срока</b>'],role:'Заместитель директора по учебной части',img:'check_cut.png',logo:'logo_w.png',sub:'#4b32c9',subhl:'#ffd23c'}];
const chunks=JSON.parse(fs.readFileSync('chunks.json','utf8'));
const logos={};['logo.png','logo_w.png'].forEach(f=>logos[f]='data:image/png;base64,'+fs.readFileSync(f).toString('base64'));
const imgs={};['lost_cut.png','trophy_cut.png','check_cut.png'].forEach(f=>imgs[f]='data:image/png;base64,'+fs.readFileSync(f).toString('base64'));
const base=`${css}*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Manrope;background:transparent}
.h{position:absolute;left:60px;right:60px;top:230px;font:800 92px/1.05 Manrope;white-space:nowrap;letter-spacing:-2px}.h b{font-weight:800}
.role{position:absolute;left:60px;top:1210px;font:700 30px Manrope;padding:12px 26px;border-radius:40px;background:rgba(255,255,255,.2);backdrop-filter:blur(8px)}
.logo{position:absolute;top:100px;left:60px}.logo img{height:58px}
.card-sh{position:absolute;left:40px;top:560px;width:1000px;height:620px;border-radius:44px;box-shadow:0 34px 70px rgba(10,20,70,.4)}
.bl{position:absolute;border-radius:50%;background:rgba(255,255,255,.14)}
.sticker{position:absolute;right:36px;top:462px;width:190px}.sticker img{width:100%;display:block;filter:drop-shadow(0 20px 22px rgba(0,0,0,.28))}
.subs{position:absolute;left:60px;right:60px;top:1290px;height:330px;display:flex;align-items:flex-start}
.sline{font:800 70px/1.22 Manrope;letter-spacing:-1px;width:100%}
.w{display:inline-block;margin-right:.26em;transition:none;border-radius:14px}
.prog{position:absolute;left:60px;right:60px;top:1700px;height:10px;border-radius:5px;background:rgba(255,255,255,.28)}
.prog i{position:absolute;left:0;top:0;bottom:0;border-radius:5px;background:#ffd23c}
.dots{position:absolute;left:60px;top:1730px;font:700 26px Manrope;opacity:.85}`;
function bgHTML(sc){return `<div style="position:absolute;inset:0;background:linear-gradient(165deg,${sc.bg[0]},${sc.bg[1]})"></div><div class=bl style="width:640px;height:640px;left:-220px;top:1050px"></div><div class=bl style="width:480px;height:480px;right:-170px;top:60px"></div><div class=bl style="width:300px;height:300px;right:140px;top:1500px;opacity:.7"></div><div class=card-sh></div>`;}
function topHTML(sc){return `<div class=logo><img src="${logos[sc.logo]}"></div>
<div class=h style="color:${sc.ink}"><span style="display:block">${sc.h[0]}</span><span style="display:block;color:${sc.acc}">${sc.h[1]}</span></div>
<div class=sticker><img src="${imgs[sc.img]}"></div>
<div class=role style="color:${sc.ink}">${sc.role}</div>
<div class=subs><div class=sline id=sl style="color:${sc.ink}"></div></div>
<div class=prog style="background:${sc.ink=='#fff'?'rgba(255,255,255,.28)':'rgba(13,27,61,.18)'}"><i id=pg style="background:${sc.ink=='#fff'?'#ffd23c':'#0d1b3d'}"></i></div>`;}
const drawJS=`window.draw=function(t,sc){
 const ch=${JSON.stringify(chunks)};
 const c=ch.find(c=>t>=c.s&&t<c.e)||null; const el=document.getElementById('sl');
 if(!c){el.innerHTML='';}else{
  el.innerHTML=c.w.map(([w,s,e])=>{const on=t>=s;const cur=t>=s&&t<e+0.12;
   const bg=cur?sc.subhl:'transparent';const col=cur?sc.sub:(on?sc.ink:(sc.ink=='#fff'?'rgba(255,255,255,.45)':'rgba(13,27,61,.35)'));
   return '<span class=w style="background:'+bg+';color:'+col+';padding:0 '+(cur?'12':'0')+'px;margin:0 '+(cur?'-12':'0')+'px '+0+'px">'+w+'</span>';}).join(' ');
  const age=Math.min(1,(t-c.s)/0.18); el.style.opacity=age; el.style.transform='translateY('+((1-age)*24)+'px)';}
 document.getElementById('pg').style.width=(t/${TOTAL}*100)+'%';
};`;
(async()=>{const b=await chromium.launch();
const pg=await b.newPage({viewport:{width:1080,height:1920}});
// background layers
for(let k=0;k<3;k++){const p=process.cwd()+`/bg${k}.html`;fs.writeFileSync(p,`<!doctype html><meta charset=utf-8><style>${base}</style>${bgHTML(scenes[k])}`);await pg.goto('file://'+p);await pg.waitForTimeout(500);await pg.screenshot({path:`bg${k}.png`});}
// top layers
const k=+process.argv[2],n0=+process.argv[3],n1=+process.argv[4];
const sc=scenes[k];const p=process.cwd()+`/top${k}.html`;fs.writeFileSync(p,`<!doctype html><meta charset=utf-8><style>${base}</style>${topHTML(sc)}<script>${drawJS}<\/script>`);
await pg.goto('file://'+p);await pg.waitForTimeout(700);
await pg.evaluate(()=>{document.querySelectorAll('.h span').forEach(sp=>{const w=sp.scrollWidth;const fs0=92;const mx=960;if(w>mx)sp.style.fontSize=(fs0*mx/w)+'px';});});
fs.mkdirSync('top',{recursive:true});
for(let f=n0;f<n1;f++){const t=f/30;await pg.evaluate(([t,sc])=>window.draw(t,sc),[t,sc]);
 // entrance animation of headline/sticker at scene start
 const lt=t-sc.s;const a=Math.min(1,Math.max(0,lt/0.45));const e=1-Math.pow(1-a,3);
 await pg.evaluate(([e])=>{document.querySelector('.h').style.opacity=e;document.querySelector('.h').style.transform='translateY('+((1-e)*50)+'px)';const s=document.querySelector('.sticker');s.style.opacity=e;s.style.transform='scale('+(0.4+0.6*e)+') rotate('+((1-e)*-14)+'deg)';},[e]);
 await pg.screenshot({path:`top/t${String(f).padStart(5,'0')}.png`,omitBackground:true});}
await b.close();})();

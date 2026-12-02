const {chromium}=require('playwright');const fs=require('fs');
const B='/tmp/claude-0/-home-user-TEST1/513f869e-9292-59bf-9428-803d9243f8db/scratchpad/build/node_modules/@fontsource/manrope/';
const css=['cyrillic-800','latin-800'].map(s=>`@import url("${B}${s}.css");`).join('');
const caps=['Переехали с&nbsp;ребёнком в&nbsp;новую страну','но местные школы вызывают вопросы?','Лучшее решение — онлайн-школа <b>SHKOLA</b>','Опытные преподаватели','Полноценная социализация','Аттестат государственного образца','Привычный школьный день','Переходите по&nbsp;ссылке, чтобы попробовать бесплатно'];
const logo=fs.readFileSync('logo_w.png').toString('base64');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
for(let i=0;i<caps.length;i++){
 fs.writeFileSync('c.html',`<!doctype html><meta charset=utf-8><style>${css}*{margin:0}body{width:1080px;height:1920px;background:transparent;font-family:Manrope}
 .c{position:absolute;left:60px;right:60px;top:1330px;text-align:center;font:800 58px/1.5 Manrope}.c span{background:#1f5fd6;color:#fff;padding:8px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,20,80,.35);-webkit-box-decoration-break:clone;box-decoration-break:clone}
 .l{position:absolute;top:110px;left:0;right:0;text-align:center}.l img{height:64px;filter:drop-shadow(0 4px 14px rgba(0,0,0,.35))}</style>
 <div class=l><img src="data:image/png;base64,${logo}"></div><div class=c><span>${caps[i]}</span></div>`);
 await pg.goto('file://'+process.cwd()+'/c.html');await pg.waitForTimeout(500);await pg.screenshot({path:`cap${i}.png`,omitBackground:true});}
await b.close();})();

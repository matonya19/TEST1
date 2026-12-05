const {chromium}=require('playwright');const fs=require('fs');const SC=require('./scenes.js');
const B='/tmp/claude-0/-home-user-TEST1/513f869e-9292-59bf-9428-803d9243f8db/scratchpad/build/node_modules/@fontsource/manrope/';
const css=['cyrillic-700','cyrillic-800','latin-800'].map(s=>`@import url("${B}${s}.css");`).join('');
const TOTAL=88.51;
const base=`${css}*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:#f1f0ec;font-family:Manrope;position:relative;overflow:hidden;color:#0d1b3d}
.faint{position:absolute;inset:0;font:800 110px/1.4 Manrope;color:rgba(13,27,61,.045);padding:200px 60px;letter-spacing:6px;word-break:break-all}
.logo{position:absolute;top:96px;left:0;right:0;text-align:center}.logo img{height:54px}
.h{position:absolute;left:70px;right:70px;top:290px}
.ln{display:block;margin-bottom:8px;position:relative;width:fit-content}
.ln.s{font:800 66px/1.12 Manrope;letter-spacing:-1px}.ln.m{font:800 82px/1.1 Manrope;letter-spacing:-1.8px}
.ln .in{display:inline-block;white-space:nowrap;clip-path:inset(-10px 100% -10px 0);animation:wr var(--d) linear both;animation-delay:var(--s)}
.ln .pen{position:absolute;top:50%;width:22px;height:170px;margin-top:-40px;background:linear-gradient(#2457c4 0 22%,#fff 22% 38%,#d9d9d9);border-radius:10px;transform-origin:bottom left;rotate:38deg;box-shadow:0 8px 16px rgba(0,0,0,.25);left:0;opacity:0;animation:pen var(--d) linear forwards;animation-delay:var(--s)}
@keyframes wr{from{clip-path:inset(-10px 100% -10px 0)}to{clip-path:inset(-10px -10px -10px 0)}}
@keyframes pen{0%{left:0;opacity:1}98%{left:100%;opacity:1}100%{left:100%;opacity:0}}
b.o{color:#e8591f;font-weight:800}b.b{color:#2457c4;font-weight:800}
.st{position:absolute;opacity:0;animation:pop .8s cubic-bezier(.2,.9,.3,1.2) both;animation-delay:var(--s)}
.st img{display:block;width:100%;filter:drop-shadow(0 26px 28px rgba(0,0,0,.22));animation:fl 3.4s ease-in-out infinite}
@keyframes pop{0%{opacity:0;transform:scale(.3) rotate(-14deg) translateY(80px)}60%{opacity:1;transform:scale(1.1) rotate(4deg)}100%{opacity:1;transform:scale(1) rotate(var(--r))}}
@keyframes fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-18px)}}
.cap{position:absolute;left:50px;right:50px;top:1560px;text-align:center;font:700 40px/1.3 Manrope;background:#fff;border-radius:30px;padding:24px 32px;box-shadow:0 10px 28px rgba(0,0,0,.12);animation:fade .4s both}
@keyframes fade{from{opacity:0}to{opacity:1}}`;
const logo=fs.readFileSync('logo.png').toString('base64');
function page(sc,dur){
  const lens=sc.h.map(([txt])=>txt.replace(/<[^>]+>|&nbsp;/g,' ').length);
  const tot=lens.reduce((a,b)=>a+b,0);
  const avail=Math.max(1.0,dur*(dur<4?0.86:0.72)-0.3-0.1*sc.h.length);
  let t=0.3,h='';
  sc.h.forEach(([txt,size],i)=>{const d=Math.max(.5,Math.min(lens[i]*.07,avail*lens[i]/tot));
    h+=`<span class="ln ${size?'s':'m'}"><span class=in style="--d:${d}s;--s:${t}s">${txt}</span><span class=pen style="--d:${d}s;--s:${t}s"></span></span>`;t+=d+(dur<4?.08:.15);});
  const st=sc.st.map(([im,l,tp,w,r,dl])=>`<div class=st style="left:${l}px;top:${tp}px;width:${w}px;--r:${r}deg;--s:${dl}s"><img src="${im}_cut.png"></div>`).join('');
  return `<!doctype html><meta charset=utf-8><style>${base}</style><div class=faint>5 · 84:4 · ¾ · 7×8 · +3 · = · ÷ · 56 · 12 · x² · 6÷2 ·</div><div class=logo><img src="data:image/png;base64,${logo}"></div><div class=h>${h}</div>${st}<div class=cap>${sc.c}</div>`;
}
(async()=>{const k=+process.argv[2];const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
const sc=SC[k];const end=k+1<SC.length?SC[k+1].s:TOTAL;const dur=end-sc.s;const n=Math.round(dur*30);
const p=process.cwd()+`/sc${k}.html`;fs.writeFileSync(p,page(sc,dur));await pg.goto('file://'+p);await pg.waitForTimeout(900);
await pg.evaluate(()=>{document.querySelectorAll('.ln').forEach(l=>{const i=l.querySelector('.in');const w=i.scrollWidth;if(w>930){const fs=parseFloat(getComputedStyle(l).fontSize);l.style.fontSize=(fs*930/w*0.99)+'px';}});});
fs.mkdirSync(`fr/${k}`,{recursive:true});await pg.evaluate(()=>document.getAnimations().forEach(a=>a.pause()));
for(let f=0;f<n;f++){await pg.evaluate(t=>document.getAnimations().forEach(a=>{a.currentTime=t}),f/30*1000);await pg.screenshot({path:`fr/${k}/f${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:90});}
await b.close();console.log('scene',k,n);})();

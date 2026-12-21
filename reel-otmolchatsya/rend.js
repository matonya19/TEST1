const {chromium}=require('playwright');const fs=require('fs');
const [,,from,to]=process.argv;
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
await pg.goto('file://'+process.cwd()+'/ov.html');await pg.waitForFunction('window.ready');
fs.mkdirSync('fr',{recursive:true});
if(from==='chk'){for(const t of to.split(',')){await pg.evaluate(t=>setT(t),+t);await pg.screenshot({path:`c${t}.png`,omitBackground:true});}}
else for(let f=+from;f<+to;f++){await pg.evaluate(t=>setT(t),f/30);await pg.screenshot({path:`fr/f${String(f).padStart(5,'0')}.png`,omitBackground:true});}
await b.close()})();

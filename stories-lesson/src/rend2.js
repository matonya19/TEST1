const {chromium}=require('playwright');const fs=require('fs');
const [,,id,from,to]=process.argv;
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
await pg.goto(`file://${process.cwd()}/plain.html?id=${id}`);await pg.waitForFunction('window.ready');
const dir=`pl_${id}`;fs.mkdirSync(dir,{recursive:true});
if(from==='chk'){for(const t of to.split(',')){await pg.evaluate(t=>setT(t),+t);await pg.screenshot({path:`p_${id}_${t}.png`});}}
else for(let f=+from;f<+to;f++){await pg.evaluate(t=>setT(t),f/30);await pg.screenshot({path:`${dir}/f${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:93});}
await b.close()})();

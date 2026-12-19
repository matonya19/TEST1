const {chromium}=require('playwright');const fs=require('fs');
const [,,id,layer,from,to]=process.argv;
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
await pg.goto(`file://${process.cwd()}/st.html?id=${id}&layer=${layer}`);await pg.waitForFunction('window.ready');
const dir=`fr_${id}_${layer}`;fs.mkdirSync(dir,{recursive:true});
if(from==='chk'){for(const t of to.split(',')){await pg.evaluate(t=>setT(t),+t);await pg.screenshot({path:`c_${id}_${layer}_${t}.png`,omitBackground:layer=='front'});}}
else for(let f=+from;f<+to;f++){await pg.evaluate(t=>setT(t),f/30);
 if(layer=='back')await pg.screenshot({path:`${dir}/f${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:92});
 else await pg.screenshot({path:`${dir}/f${String(f).padStart(5,'0')}.png`,omitBackground:true});}
await b.close()})();

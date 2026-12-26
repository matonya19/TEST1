const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [a,b]=[+process.argv[2],+process.argv[3]];const br=await chromium.launch();const pg=await br.newPage({viewport:{width:1080,height:1920}});
await pg.goto('file://'+process.cwd()+'/g.html');await pg.waitForFunction('window.ready');fs.mkdirSync('fr',{recursive:true});
for(let i=a;i<b;i++){await pg.evaluate(t=>setT(t),i/30);await pg.screenshot({path:`fr/f${String(i+1).padStart(5,'0')}.jpg`,type:'jpeg',quality:93});}
await br.close()})();

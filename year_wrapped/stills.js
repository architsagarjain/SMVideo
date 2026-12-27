// node stills.js <outdir>
const { chromium } = require('playwright'); const fs=require('fs'), path=require('path');
(async()=>{const o=process.argv[2]; fs.mkdirSync(o,{recursive:true}); const d=JSON.parse(fs.readFileSync(path.join(__dirname,'data.json')));
const b=await chromium.launch({args:['--allow-file-access-from-files']}); const p=await b.newPage({viewport:{width:1080,height:1920}}); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.join(__dirname,'board.html'));
let i=0; for(const n of ['cover','p1','p2','p3','p4','p5','p6','p7','end']){await p.evaluate(([n,d])=>show(n,d),[n,d]);await p.waitForTimeout(150);await p.screenshot({path:`${o}/${i++}_${n}.png`})}
await b.close()})();

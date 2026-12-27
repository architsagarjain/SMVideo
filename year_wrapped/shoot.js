// node shoot.js stills OUTDIR t1,t2,...   |   node shoot.js video OUT.mp4 START_FRAME END_FRAME
const { chromium } = require('playwright'); const fs=require('fs'),path=require('path'),{spawn}=require('child_process');
(async()=>{const [mode,o,a,z]=process.argv.slice(2);const d=JSON.parse(fs.readFileSync(path.join(__dirname,'data.json')));d.lamps=JSON.parse(fs.readFileSync(path.join(__dirname,'assets/lamps.json')));
const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.join(__dirname,'reel.html'));const sc=await p.evaluate(d=>init(d),d);
const grab=async(t,q)=>Buffer.from((await p.evaluate(([t,q])=>{draw(t);return cv.toDataURL('image/jpeg',q)},[t,q])).split(',')[1],'base64');
if(mode=='stills'){fs.mkdirSync(o,{recursive:true});console.log(sc.map(s=>s[0]+' '+s[1].toFixed(2)).join('  '));for(const t of a.split(','))fs.writeFileSync(`${o}/${(+t).toFixed(2).padStart(5,'0')}.jpg`,await grab(+t,.93))}
else{const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-threads','2',o],{stdio:['pipe','inherit','inherit']});
for(let i=+a;i<+z;i++){if(!f.stdin.write(await grab(i/30,.97)))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close()})();

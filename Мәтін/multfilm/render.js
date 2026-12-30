// node render.js TL.json OUTDIR t1,t2,...            -> кадрлар
// node render.js TL.json OUT.mp4 --range from to       -> видео бөлігі
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{spawn}=require('child_process');
(async()=>{const [tl,out,a,f,to]=process.argv.slice(2);const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.resolve(__dirname,'page.html'));await p.evaluate(x=>init(x),JSON.parse(fs.readFileSync(tl)));
if(a!='--range'){fs.mkdirSync(out,{recursive:true});for(const t of a.split(',')){fs.writeFileSync(`${out}/${(+t).toFixed(2).padStart(6,'0')}.jpg`,Buffer.from(await p.evaluate(t=>shot(t),+t),'base64'))}}
else{const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
for(let i=+f;i<+to;i++){if(!ff.stdin.write(Buffer.from(await p.evaluate(t=>shot(t,.95),i/30),'base64')))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await b.close()})();

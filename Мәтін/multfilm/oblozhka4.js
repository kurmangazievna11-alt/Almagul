const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.goto('file:///home/user/Almagul/'+encodeURI('Мәтін/multfilm/page.html'));
await p.evaluate(x=>init(x),JSON.parse(fs.readFileSync('.matin/tungi-mult-4/tl.json')));
const d=await p.evaluate(()=>{const t=20;g.setTransform(1,0,0,1,0,0);kit(260,-60,3,.6);glow(720,560,900,'rgba(255,205,130,.55)');ghost(735,1560,1.85,3,0);for(const q of[-1,1]){glow(735+q*46,561,130,'rgba(200,220,255,.6)');el(735+q*46,561,17,11,'#f2f7ff')}motes(3,600,700,650,.9,60);bust(420,1030,1.1,{t:3,wide:.2,fear:1,blink:1,turn:12,look:15,tear:.4,tilt:.04});
g.fillStyle=rg(540,900,1250,[0,'rgba(0,0,0,0)'],[.5,'rgba(0,0,0,.05)'],[1,'rgba(0,0,5,.85)']);g.fillRect(0,0,W,H);
g.fillStyle=lg(0,1180,0,1920,[0,'rgba(0,0,0,0)'],[.25,'rgba(3,2,10,.85)'],[1,'rgba(3,2,10,1)']);g.fillRect(0,1180,W,740);
g.shadowColor='#f22';g.shadowBlur=45;txt('ТҮНГІ',540,1375,140,'#fff',900);txt('ҚОҢЫРАУ',540,1515,140,'#fff',900);g.shadowBlur=0;rr(400,1620,280,86,43,'#ff4040');txt('Финал',540,1664,46,'#fff',900);return cv.toDataURL('image/jpeg',.93).slice(23)});
fs.writeFileSync('Дайын/tungi-mult-4_обложка.jpg',Buffer.from(d,'base64'));await b.close()})()

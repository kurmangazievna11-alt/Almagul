const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.goto('file:///home/user/Almagul/'+encodeURI('Мәтін/multfilm/page.html'));
await p.evaluate(x=>init(x),JSON.parse(fs.readFileSync('.matin/tungi-mult-1/tl.json')));
const d=await p.evaluate(()=>{const t=20;g.setTransform(1,0,0,1,0,0);cam(540,960,1,()=>{g.save();g.filter='blur(8px)';g.translate(-350,0);hall(3);g.restore();g.fillStyle='rgba(5,4,16,.55)';g.fillRect(-200,-200,1500,2400);
ghost(540,1420,1.75,3,1,1);bust(540,1030,1.1,{t:3,phone:1,wide:1,fear:1,gape:1,blink:1,look:14,tear:.4})});
g.fillStyle=rg(540,900,1250,[0,'rgba(0,0,0,0)'],[.5,'rgba(0,0,0,.05)'],[1,'rgba(0,0,5,.85)']);g.fillRect(0,0,W,H);
g.fillStyle=lg(0,1180,0,1920,[0,'rgba(0,0,0,0)'],[.25,'rgba(3,2,10,.85)'],[1,'rgba(3,2,10,1)']);g.fillRect(0,1180,W,740);
g.shadowColor='#f22';g.shadowBlur=45;txt('ТҮНГІ',540,1375,140,'#fff',900);txt('ҚОҢЫРАУ',540,1515,140,'#fff',900);g.shadowBlur=0;rr(400,1620,280,86,43,'#ff4040');txt('1-бөлім',540,1664,46,'#fff',900);return cv.toDataURL('image/jpeg',.93).slice(23)});
fs.writeFileSync('Дайын/tungi-mult-1_обложка.jpg',Buffer.from(d,'base64'));await b.close()})()

const {createCanvas,GlobalFonts,loadImage}=require('@napi-rs/canvas');
const fs=require('fs'),{once}=require('events');
for(const w of ['Black','ExtraBold','Bold','Medium'])GlobalFonts.registerFromPath('font/'+w+'.otf',w);
const C=createCanvas(1080,1920),g=C.getContext('2d'),tl=require('./timeline.json');
const W='#fffdf6',Y='#ffdb18',K='#100f13',L='#c8b3ff',A='#24202e',G='#bcb9b9';
function box(x,y,w,h,c,r=0){g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}
function txt(s,x,y,size,c=W,align='left',weight='Black',max=945){
  g.font=size+'px '+weight;g.fillStyle=c;g.textAlign=align;g.textBaseline='middle';g.fillText(s,x,y,max)
}
function line(x,y,X,Y,c,w=2,d=[]){g.strokeStyle=c;g.lineWidth=w;g.setLineDash(d);g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke();g.setLineDash([])}
const clamp=x=>Math.max(0,Math.min(x,1)),ease=x=>1-(1-clamp(x))**3;
function place(x,y,rot,scale,fn){g.save();g.translate(x,y);g.rotate(rot);g.scale(scale,scale);fn();g.restore()}
function star(x,y,s,c){
 g.beginPath();g.moveTo(x,y-s);for(let i=0;i<4;i++){let t=(i-1)*Math.PI/2;g.quadraticCurveTo(x,y,x+s*Math.cos(t+Math.PI/2),y+s*Math.sin(t+Math.PI/2))}g.fillStyle=c;g.fill()
}
function label(title,n){
 box(60,171,107,51,Y,10);txt('국내',113,198,34,K,'center','ExtraBold')
 txt(title,190,199,35,W,'left','Bold');txt('요즘왜떠',960,199,37,W,'right')
 for(let i=0;i<3;i++)box(60+304*i,249,292,6,i<=n?Y:'#43404a',3)
}
function source(s){txt(s,65,1303,29,'#ccc8c7','left','Medium')}
function subs(t){
 const c=tl.captions.find(c=>t>=c.start&&t<c.end);if(!c)return
 const parts=c.text.split('**');let size=74
 function measure(){g.font=size+'px Black';return parts.map(p=>g.measureText(p).width)}
 let widths=measure(),sum=a=>a.reduce((a,b)=>a+b,0)
 while(sum(widths)>913){size--;widths=measure()}
 let x=505-sum(widths)/2;parts.forEach((s,i)=>{txt(s,x,1440+(1-ease((t-c.start)/.115))*14,size,i%2?Y:W);x+=widths[i]})
}
function ticket(x,y,w,h){
 g.save();g.shadowBlur=36;g.shadowColor='#0008';g.shadowOffsetY=18;
 g.beginPath();g.moveTo(x,y);g.lineTo(x+w,y);g.lineTo(x+w,y+h);
 for(let i=0;i<36;i++){g.lineTo(x+w-(i+.5)*w/36,y+h-12);g.lineTo(x+w-(i+1)*w/36,y+h)}
 g.closePath();g.fillStyle='#fff9e8';g.fill();g.restore()
}
function receipt(t){
 let progress=ease((t-6.45)/.45),cash=ease((t-10.14)/.33)
 place(510,840+825*(1-progress),-.036*(1-cash),1,()=>{
  ticket(-416,-425,832,710+132*cash)
  txt('포켓CU',-362,-354,50,K);txt('예약 판매 기록',362,-350,39,K,'right','Bold')
  line(-362,-290,362,-290,K,3,[10,9])
  txt('판매 기간',-362,-214,45,K,'left','Bold');txt('총 22일',359,-213,66,K,'right')
  txt('한 사람 최다',-362,-96,47,K,'left','Bold')
  let z=ease((t-8.17)/.45);if(z>0){box(108,-156,259*z,115,Y,6);txt('90개',350,-94,89,K,'right')}
  line(-362,-3,362,-3,K,3,[10,9])
  if(t<10.15){
   let count=Math.floor(90*ease((t-7.14)/1.48))
   for(let j=0;j<90;j++){let x=-358+(j%18)*40,y=37+Math.floor(j/18)*39;box(x,y,31,29,j<count?K:'#ddd8ce',6)}
  }else{
   txt('5,900원 × 90개',-354,73,56,K);txt('정가 환산',357,75,36,K,'right','Bold');
   let q=ease((t-11.48)/.28)
   if(q>0){box(-359,146,720*q,157,Y,6);txt('531,000원',342,232,127,K,'right')}
   else for(let i=0;i<4;i++)box(145+i*53,214,20,20,K,10)
  }
 })
}
function foil(t){
 const f=g.createLinearGradient(-180,-200,170,236)
 ;['#fdf9be','#ffc4d3','#bab3ff','#a8f3ef','#f6e9aa','#d5b6ff'].forEach((c,i)=>f.addColorStop(i/5,c));return f
}
function card(x,y,w,angle,idx,t,face=false,focus=false){
 place(x,y,angle,w/300,()=>{
  g.save();g.shadowColor='#05000c99';g.shadowBlur=14;g.shadowOffsetY=10;box(-150,-208,300,416,focus?Y:foil(t),21);g.restore()
  box(-143,-201,286,402,face?'#f9f4e8':focus?'#241834':'#28203c',17)
  if(face){
   txt('포토카드',0,-141,40,K,'center');txt('1장',0,-20,135,K,'center');box(-114,76,228,76,Y,10);txt('랜덤',0,114,49,K,'center')
  }else{
   let c=focus?Y:foil(t)
   for(let j=0;j<4;j++){
    g.save();g.translate(0,0);g.rotate(-.46+.34*j);g.beginPath();g.ellipse(0,0,75,144,0,0,Math.PI*2);g.strokeStyle='#b1a4ff6b';g.lineWidth=3;g.stroke();g.restore()
   }
   star(-93,-144,29,c);star(95,144,29,c);if(focus&&t>=25)star(0,0,88,Y);else txt(String(idx).padStart(2,'0'),0,4,114,c,'center')
  }
  g.save();g.beginPath();g.roundRect(-147,-205,294,410,18);g.clip();
  let u=((t*.57+idx*.03)%1)*940-470,d=g.createLinearGradient(u-90,-25,u+70,17);d.addColorStop(0,'#fff0');d.addColorStop(.5,'#ffffff40');d.addColorStop(1,'#fff0');box(-151,-209,302,418,d);g.restore()
 })
}
function album(t){
 let pick=ease((t-19.68)/.45),end=ease((t-22.6)/.52)
 if(t<22.6){
  txt('메뉴 2종',65,372,72,W);txt('포토카드 15종',65,486,108,Y)
  for(let i=0;i<15;i++){
   const a=ease((t-17.19-i*.034)/.44);if(!a)continue
   let x=159+i%5*174,y=681+Math.floor(i/5)*227
   if(i===7&&pick>0)continue
   g.save();g.globalAlpha=a*(1-.72*pick);card(x,y+100*(1-a),148*a,0,i+1,t);g.restore()
  }
  if(pick>0){
   let turn=clamp((t-20.65)/.42)
   g.save();g.translate(507,895);g.scale(Math.max(.02,Math.abs(Math.cos(turn*Math.PI))),1)
   card(0,0,148+300*pick,-.072*pick,8,t,turn>.5,true);g.restore()
  }
  source('구성 예시  ·  BGF리테일  2026.11.02')
 }else{
  let answer=ease((t-24.98)/.36)
  txt('CU가 꼽은 인기 비결',63,363,63,W)
  txt(answer>0?'모으는 재미':'15종 중 한 장',60,508,118,answer>0?Y:L)
  for(let i of [-2,2,-1,1,0]){
   const r=i*.294*end;
   card(514+Math.sin(r)*437,904+(1-Math.cos(r))*437-32*answer*(i===0),370,r,8+i,t,i===0&&answer===0,i===0)
  }
  for(let i=0;i<5;i++){let z=18+13*Math.cos(t*6+i*2);star([102,803,627,184,878][i],[724,694,1194,1193,817][i],z*answer,Y)}
  source('카드 구성 예시  ·  BGF리테일  2026.12.08')
 }
}
async function run(){
 const product=await loadImage('product.jpg'),store=await loadImage('intro.jpg')
 let preview=process.argv.includes('--preview'), frames=preview?[10,49,139,230,279,370,474,553,636,720,804]:Array.from({length:828},(_,i)=>i)
 for(const n of frames){
  let t=n/30;box(0,0,1080,1920,'#0c0b0e')
  if(t<4.02){
   label('CU 원이 도시락',0)
   txt('도시락을 혼자',59,358,81,Y)
   if(t<1.05){txt('몇 개까지 살까?',56,482,117,W)}
   else{
    let p=ease((t-1.05)/.18);box(60,411,295*p,140,Y,10)
    txt('90개',79,482,121,K);txt('나 샀다고?',363,483,107,W)
   }
   g.drawImage(product,35,586,1010,666)
   source('사진 인용  ·  BGF리테일  2026.12.08')
  }else if(t<13.97){
   label('한 사람의 장바구니',1)
   let bg=await loadImage('build/shot'+String(n-120).padStart(3,'0')+'.jpg')
   g.drawImage(bg,0,282);box(0,282,1080,1080,'#0c0b0e2b')
   box(30,305,154,53,'#000a',7);txt('자료화면',107,331,30,W,'center','Bold')
   const fl=g.createLinearGradient(0,924,0,1362);fl.addColorStop(0,'#0c0b0e00');fl.addColorStop(1,'#0c0b0e');box(0,924,1080,438,fl)
   if(t<6.45){
    txt('리센느 원이 × CU',54,989,69,Y);txt('원이 도시락',47,1138,146,W)
    txt('포켓CU 예약 판매',59,1252,41,W,'left','Bold')
   }else{receipt(t);source('정가 기준  ·  BGF리테일  2026.12.08')}
  }else if(t<17.29){
   label('메뉴와 포토카드',2)
   txt('고를 수 있는 건',58,375,79,W)
   txt('메뉴 두 가지',54,507,123,Y)
   g.drawImage(store,90,580,900,657)
   box(38,1238,996,90,'#0c0b0e')
   txt('김치제육',287,1270,53,W,'center');txt('간장찜닭',747,1270,53,W,'center')
   line(518,1240,518,1296,Y,4);txt('사진 인용  ·  BGF리테일  2026.11.02',62,1347,28,G,'left','Medium')
  }else{label('메뉴와 포토카드',2);album(t)}
  subs(t)
  if(preview)fs.writeFileSync('build/p'+String(n).padStart(3,'0')+'.jpg',C.toBuffer('image/jpeg',92))
  else if(!process.stdout.write(C.data()))await once(process.stdout,'drain')
 }
}
run().catch(err=>{console.error(err);process.exit(1)})

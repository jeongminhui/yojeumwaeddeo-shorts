// Korean kinetic captions and scene choreography, rendered at native 30 fps.
const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas')
const sharp=require('sharp'),fs=require('fs'),events=require('events')
const {segments,captions,frames}=require('./timeline.json')
const W=1080,H=1920,c=createCanvas(W,H),g=c.getContext('2d')
GlobalFonts.registerFromPath('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc','kr')
GlobalFonts.registerFromPath('/usr/share/fonts/truetype/artifacts/inter/Inter_700Bold.ttf','sans')
GlobalFonts.registerFromPath('/usr/share/fonts/truetype/artifacts/dm-mono/DMMono_400Regular.ttf','type')
const black='#070708',yellow='#ffda15',cream='#fff9eb',white='#ffffff',red='#d62515'
const clamp=(t)=>Math.min(1,Math.max(0,t)),lerp=(a,b,x)=>a+(b-a)*x
const ease=x=>1-(1-clamp(x))**3,pop=x=>1-Math.cos(8.7*clamp(x))*Math.exp(-5.7*clamp(x))
const A={},K=Object.fromEntries(segments.map(s=>[s[0],s[1]]))
const ctx=(x,y,r=0,z=1)=>{g.save();g.translate(x,y);g.rotate(r);g.scale(z,z)}
function fill(x,y,w,h,col,r=0){g.fillStyle=col;g.beginPath();if(!r)g.rect(x,y,w,h);else g.roundRect(x,y,w,h,r);g.fill()}
function circ(x,y,r,col){g.fillStyle=col;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()}
function rule(x,y,xx,yy,w,color){g.strokeStyle=color;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(xx,yy);g.stroke()}
function fade(top,bottom,vals){
 let grad=g.createLinearGradient(0,top,0,bottom)
 for(const [i,s] of vals)grad.addColorStop(i,s)
 fill(0,top,W,bottom-top,grad)
}
function font(sz,f='kr',ls=-.044){g.font=sz+'px "'+f+'"';g.textAlign='center';g.textBaseline='alphabetic';g.letterSpacing=Math.round(ls*sz)+'px';g.lineJoin='round'}
function tx(text,x,y,sz,color=white,width=900,bold=.028,f='kr',ls=-.044){
 font(sz,f,ls);let m=g.measureText(text),sf=Math.min(1,width/m.width)
 ctx(x,y,0,sf)
 const ty=(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2
 if(bold>0){g.strokeStyle=color;g.lineWidth=sz*bold;g.strokeText(text,0,ty)}
 g.fillStyle=color;g.fillText(text,0,ty);g.restore()
}
function label(x,y,w,h,text,col,fg,sz,r=12){
 fill(x-w/2,y-h/2,w,h,col,r);tx(text,x,y,sz,fg,w-24,.021)
}
function light(x,y,sz,col){
 let gradient=g.createRadialGradient(x,y,0,x,y,sz)
 gradient.addColorStop(0,col);gradient.addColorStop(1,'rgba(253,156,35,0)')
 fill(x-sz,y-sz,sz*2,sz*2,gradient)
}
function img(key,cy,wd,dx=0){
 let b=A[key],ht=wd*b.height/b.width
 g.drawImage(b,(W-wd)/2+dx,cy-ht/2,wd,ht)
}
function rain(t,n=76){
 g.save();g.beginPath();g.rect(0,231,W,1210);g.clip()
 for(let i=0;i<n;i++){
  let u=(i*431%97)/97, speed=680+1620*u,l=10+u*45,tt=t*speed+i*143.6
  let x=(200000+i*771.88-tt*.123)%1200-60,y=181+tt%1380
  rule(x,y,x-5*u,y+l,.6+1.45*u,'rgba(201,229,255,'+(.07+u*.29)+')')
 }
 g.restore()
}
function picture(k,t,time,dy=0,wet=false){
 const key=wet?k+'2':k
 const cy=921+dy
 let wd=1130,dx=0
 if(k=='queue'||k=='counter'||k=='line'){
  wd=1170;dx=lerp(-35,29,clamp(.04+time*.91))
  if(k=='line')dx=-dx
 }else if(k=='lunch') {wd=1120;dx=0}
 else if(k=='carton'){wd=1100}
 else if(k=='macro'){wd=1135;dx=lerp(23,-23,clamp(time))}
 else if(k=='detail'){wd=1180;dx=-18+32*clamp(time)}
 img(key,cy,wd,dx)
 if(wet){rain(t);light(320,578,270,'rgba(255,175,50,.13)')}
}
function screenEdges(hook){
 fade(0,hook?582:448,[[0,black],[.76,black],[1,'#07070800']])
 fade(1180,1608,[[0,'#07070800'],[.45,'#070708b4'],[.81,black],[1,black]])
 fill(0,1608,W,320,black)
}
function brand(t){
 label(111,158,99,54,'국내',yellow,black,32,9)
 tx('요즘왜떠',247,158,37,white,142,.04)
 tx('3D 재구성',904,158,29,'#b6b6b8',170,.015)
}
function head(t){
 if(t<K[2]){
  tx('새벽 4시 오픈런',520,289,88,yellow,905,.046)
  tx('햄버거 때문일까?',520,418,107,white,918,.054)
 }else if(t<6.38){
  tx('12월 10일  ·  국내 첫 출시',512,293,68,white,930,.037)
 }else if(t<K[3]){
  tx('치이카와 해피밀',520,294,89,yellow,890,.044)
 }else if(t<K[4]){
  tx('한 세트에 하나씩',520,291,77,white,850,.045)
 }else if(t<K[6]){
  tx('출시 첫날',520,292,80,yellow,838,.041)
 }else if(t<K[7]){
  tx('한 번에 다 못 모아요',520,288,81,yellow,905,.042)
 }else if(t<K[8]){
  tx('첫날부터 오픈런',520,290,77,white,911,.046)
 }else if(t<K[9]){
  tx('두 번째 출시일은?',520,291,77,yellow,903,.046)
 }else{
  tx('한정판이라면…',519,290,78,yellow,884,.046)
 }
}
const emph=['햄버거 세트','새벽 4시','줄','10일','처음','맥도날드','치이카와 해피밀','4,800원','하나씩','문 열자마자','품절','8종','4종씩','모으려는','첫날','4종','17일','한정판','줄 서서라도']
function caption(t){
 let i=captions.findLastIndex(e=>e[0]<=t+.011)
 let [at,txt]=captions[i],word=emph[i],id=txt.indexOf(word)
 const a=id==-1?[txt]:[txt.slice(0,id),word,txt.slice(id+word.length)]
 const size=78,sz=846
 font(size)
 const widths=a.map(s=>g.measureText(s).width),ww=widths.reduce((a,b)=>a+b)
 const scale=Math.min(sz/ww,1)
 ctx(505,1398+Math.round((1-ease((t-at+.011)/.111))*8),0,scale)
 let x=-ww/2
 for(let pass=0;pass<2;pass++){
  x=-ww/2
  for(let j=0;j<a.length;j++){
   if(a[j]){
    let col=j==1?yellow:white;g.textAlign='left'
    g.lineWidth=pass?3.6:15;g.strokeStyle=pass?col:'#080609'
    g.strokeText(a[j],x,26)
    if(pass){g.fillStyle=col;g.fillText(a[j],x,26)}
   }
   x+=widths[j]
  }
 }
 g.restore()
}
function clock(t){
 const q=clamp((t-1.41)/.23)
 ctx(242,1112,-.045,Math.max(.005,pop(q)))
 fill(-156,-56,314,115,'#0c1020ed',26)
 circ(-120,0,9,'#ff4329');tx('04:00',16,0,77,cream,236,0,'type',-.063)
 g.restore()
}
function tag(t){
 const wh=t<10.05,dt=t-(wh?K[3]:10.05)
 ctx(wh?718:284,wh?586:609,(wh?.08:-.063)*pop(dt/.3),Math.max(.001,pop(dt/.31)))
 g.shadowColor='#57130065';g.shadowBlur=26;g.shadowOffsetY=11
 fill(-188,-75,376,150,wh?yellow:cream,24)
 g.shadowColor='#00000000';circ(-153,0,11,'#622323')
 tx(wh?'4,800원':'피규어 1개',15,0,wh?82:65,black,289,.042)
 g.restore()
}
function soldout(t){
 let dt=t-12.387;if(dt<0)return
 fill(0,328,1080,1072,'rgba(0,0,0,'+(.38*ease(dt/.18))+')')
 let swing=.14*Math.cos(7.3*dt)*Math.exp(-dt*2.6)-.038
 ctx(501,470-780*(1-ease(dt/.28)),swing)
 rule(0,0,-236,313,10,'#fff3d6');rule(0,0,236,313,10,'#fff3d6')
 circ(0,0,17,cream)
 g.shadowColor='#10010066';g.shadowBlur=23;g.shadowOffsetY=23
 fill(-344,266,688,365,cream,29);g.shadowColor='#00000000'
 fill(-328,282,656,333,'#cd251e',23);fill(-322,288,644,321,cream,18)
 for(let X of [-236,236]){circ(X,313,13,'#302621');circ(X-4,310,5,'#9d9487')}
 tx('일부 매장',0,376,58,black,516,.032)
 tx('품절',0,511,159,'#d82118',515,.047)
 g.restore()
}

function parcel(x,y,sz,body,rib,spin){
 ctx(x,y,spin,sz)
 fill(-51,-18,102,77,body,9);fill(-9,-14,18,73,rib)
 fill(-55,-29,110,25,body,6);fill(-9,-29,18,25,rib)
 for(let k of [-1,1]){
  ctx(15*k,-40,.53*k)
  g.strokeStyle=rib;g.lineWidth=8;g.beginPath();g.ellipse(0,0,18,10,0,0,2*Math.PI);g.stroke();g.restore()
 }
 fill(-51,-4,102,8,'#00000021')
 g.restore()
}
function rollout(t,second){
 let dt=t-(second?K[8]:K[6])
 img('haze',883,1300)
 fill(0,0,W,H,'#09030a73')
 let names=[['치이카와','하치와레','랏코','쿠리만쥬'],['우사기','모몽가','카니','시사']]
 for(let row=0;row<2;row++){
  
  let yy=second?(row?864:0):(row?1060:637)
  if(second&&!row)continue
  let x=507,y=yy+(1-ease((dt-(second?0:.13*row))/.22))*87
  ctx(x,y)
  let color=second?yellow:cream, ht=second?588:376
  fill(-431,-ht/2,862,ht,color,29)
  if(!second){
   tx(row?'12월 17일':'12월 10일',-243,-111,54,black,285,.045)
   label(309,-109,174,64,(row+1)+'차  4종',row?'#c22314':'#1c1a21',white,35,14)
   for(let u=-400;u<404;u+=22)rule(u,-53,u+12,-53,2.7,'#b6a486')
  }else{
   tx('2차 출시',0,-210,51,black,370,.02)
   tx('12월 17일',0,-76,127,black,710,.058)
   for(let u=-400;u<404;u+=22)rule(u,33,u+12,33,2.7,'#755714')
  }
  for(let j=0;j<4;j++){
   let u=-302+j*201,delay=second?.03:j*.077+row*.37
   let h=Math.max(.001,pop((dt-delay)/.29))
   parcel(u,second?131:31,h*(second?1.08:.885),row?'#dc2d15':'#ffc012',row?'#fff1bd':'#cd281b',j%2?-.054:.055)
   if(dt>delay)tx(names[row][j],u,second?230:129,second?42:39,black,173,.023)
  }
  g.restore()
 }
}
function draw(i){
 let t=i/30
 fill(0,0,W,H,black)
 
 if(t<.61)picture('macro',t,t/.61,97)
 else if(t<1.41)picture('lunch',t,0,80)
 else if(t<K[2])picture('queue',t,(t-1.41)/2.85,83,true)
 else if(t<6.38)picture('counter',t,(t-K[2])/2.12,-24,true)
 else if(t<K[3])picture('carton',t,0,-24)
 else if(t<K[4]){picture('present',t,0,-24);tag(t)}
 else if(t<K[6]){picture('counter',t,(t-K[4])/2.53,-24,true);soldout(t)}
 else if(t<K[7])rollout(t,false)
 else if(t<K[8])picture('line',t,(t-K[7])/2.5,-10,true)
 else if(t<K[9])rollout(t,true)
 else if(t<23.563)picture('detail',t,(t-K[9])/1.8,-20)
 else picture('queue',t,(t-23.563)/1.63,-25,true)
 screenEdges(t<K[2]);brand(t);head(t)
 if(t>=1.41&&t<K[2])clock(t)
 caption(t)
}
async function main(){
 let names=['queue2','line2','counter2','present','carton','detail','lunch','macro']
 await Promise.all(names.map(async k=>{
  const file='art/'+k+'.png'
  A[k]=await loadImage(await sharp(file).blur(.88).png().toBuffer())
 }))
 A.haze=await loadImage(await sharp('art/lunch.png').blur(50).png().toBuffer())
 if(process.argv.includes('preview')){
  const p=createCanvas(5*270,3*480),z=p.getContext('2d')
  const times=[.22,.9,2.54,4.72,5.66,7.58,9.3,10.79,12.96,15.65,18.19,20.88,22.32,23.79,25.05]
  for(let i=0;i<times.length;i++){
   draw(Math.round(times[i]*30));z.drawImage(c,(i%5)*270,Math.floor(i/5)*480,270,480)
  }
  fs.writeFileSync('preview.jpg',p.toBuffer('image/jpeg',92));return
 }
 for(let i=0;i<frames;i++){
  draw(i)
  if(!process.stdout.write(c.data()))await events.once(process.stdout,'drain')
 }
}
main().catch(e=>{console.error(e);process.exit(1)})


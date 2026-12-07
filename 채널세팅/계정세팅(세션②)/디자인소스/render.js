const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const out='../';
for(const [f,w,h,o] of [['profileA',800,800,'profile_A_노랑.png'],['profileB',800,800,'profile_B_검정.png'],['banner',2560,1440,'banner_2560x1440.png']]){
const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1});await p.goto('file://'+process.cwd()+'/'+f+'.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:out+o});}
await b.close();})();

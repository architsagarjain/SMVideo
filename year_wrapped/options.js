// second round of options for the cover (c) and kundli (k) slides: photographic scenes with live text, on top of reel.html
const T1=(s,x,y,z,f,col,al='center',ls=-.025)=>{c.font=`${z}px ${f}`;c.letterSpacing=ls*z+'px';c.textAlign=al;c.fillStyle=col==='gold'?goldText(y-z*.75,y):col;c.fillText(s,al=='center'?x+ls*z/2:x,y)};
const bg=(k,o={})=>{c.save();c.filter=`brightness(${o.b??1.08}) saturate(${o.s??1.08})`;const z=o.z??1.02,w=W*z,h=H*z;c.drawImage(I['sc_'+k],CX-w/2+(o.x||0),(H-h)/2+(o.y||0),w,h);c.restore()};
const shade=(y0,y1,k,a)=>{const g=c.createLinearGradient(0,y0,0,y1);g.addColorStop(0,`rgba(${k},${a})`);g.addColorStop(1,`rgba(${k},0)`);c.fillStyle=g;c.fillRect(0,Math.min(y0,y1),W,Math.abs(y1-y0))};
const sh=(k,b,f)=>{c.save();c.shadowColor=k;c.shadowBlur=b;f();c.restore()};
const num=(col,small,top)=>{T1(top.toUpperCase(),CX,170,30,'P6',small,'center',.22);T1('5,936',CX,385,236,'P8',col);T1('kundlis matched',CX,490,72,'P7',small)};
const OPT={
c1(){c.drawImage(I.sc_c1,0,0,1296,8,0,0,W,170);bg('c1',{y:140,z:1,b:1.04});{const g=c.createLinearGradient(0,0,0,430);g.addColorStop(0,'rgba(255,247,230,1)');g.addColorStop(.42,'rgba(255,247,230,.96)');g.addColorStop(1,'rgba(255,247,230,0)');c.fillStyle=g;c.fillRect(0,0,W,430)}logo(66,190,'full');T1('Your rishta year, wrapped.',CX,338,64,'P8',BR)},
c2(){bg('c2',{b:1.22,s:1.1,y:40,z:1.05});sh('rgba(70,0,14,.6)',30,()=>{logo(90,170,GOLD);T1('Your rishta year,',CX,370,96,'P8',IV);T1('wrapped.',CX,500,140,'P8','gold')})},
c3(){bg('c3',{b:1.14});sh('rgba(70,0,14,.6)',30,()=>{T1('A year of',CX,190,76,'P7',IV);T1('new beginnings.',CX,310,114,'P8','gold')})},
c4(){bg('c4',{b:1.12,z:1});sh('rgba(60,0,14,.7)',24,()=>{T1('Your year,',212,905,70,'P8',IV);T1('wrapped.',880,905,70,'P8','gold')})},
k1(){bg('k1',{b:1.2,y:0});sh('rgba(30,0,60,.55)',40,()=>num('gold',IV,'Written in the stars'))},
k2(){bg('k2',{b:1.16});shade(0,760,'150,16,46',.55);sh('rgba(70,0,14,.55)',34,()=>num('gold',IV,'Two kundlis, one knot'))},
k3(){bg('k3',{b:1.3,s:1.35});c.save();c.globalCompositeOperation='screen';rad(CX,1160,1000,[[0,'rgba(190,50,40,.6)'],[1,'rgba(120,14,70,.45)']]);c.restore();sh('rgba(40,0,30,.5)',34,()=>num('gold',IV,'When it clicks, it clicks'))},
k4(){bg('k4',{b:1.1,z:1.04,y:36});shade(0,620,'190,24,40',.5);sh('rgba(90,10,0,.5)',34,()=>num(IV,'#FFE9B0','Even pandit ji is impressed'))}
};
const optReady=Promise.all(Object.keys(OPT).map(k=>load('sc_'+k,`assets/sc_${k}.jpg`)));
function drawOpt(k){c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.filter='none';c.fillStyle='#000';c.fillRect(0,0,W,H);OPT[k]()}

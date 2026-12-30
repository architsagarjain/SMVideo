"""Flat labels of the project boards and the fleet -> .work/tex/L_*.png (90 px per scene unit). Montserrat, dark on white."""
from PIL import Image,ImageDraw,ImageFont
U=90; INK=(28,26,30); SUB=(66,63,70); WH=(255,255,255); RED=(196,18,14)
F=lambda s,w:(lambda q:(q.set_variation_by_axes([w]),q)[1])(ImageFont.truetype('assets/Montserrat.ttf',int(s)))
def fit(t,s,w,mx):
    while F(s,w).getlength(t)>mx: s-=1
    return s
def save(n,w,h,L,x=None):
    """L: (text, size, weight, colour, gap above). Left aligned at x (centred when None), the block centred in height by cap height."""
    im=Image.new('RGBA',(round(w*U),round(h*U)),(*L[0][3],0)); d=ImageDraw.Draw(im); H=sum(.7*s+g for _,s,_,_,g in L); y=(im.height-H)/2
    for t,s,wt,c,g in L:
        y+=g+.7*s; f=F(s,wt); assert f.getlength(t)<=im.width-(x or 0),(n,t); d.text((im.width/2 if x is None else x,y),t,font=f,fill=(*c,255),anchor='ms' if x is None else 'ls')
    im.save(f'.work/tex/L_{n}.png')
R={'p3':('NEW PROJECTS',[('EMBASSY','Sector 109, Gurugram',1),('L&T','SAIL ISP, Burnpur',1),('PURI CONSTRUCTION','Aerosphere, Sector 111',0),('AMBIENCE','Commercial Tower 3, Gurugram',1),('BPTP SKYNEST','Diaphragm wall',1),('SHAPOORJI PALLONJI','SPRE, Sector 46, Gurugram',0)]),
'p2':('ONGOING PROJECTS',[('BPTP AMSTORIA','Sector 102, Gurugram',1),('BPTP DOWNTOWN 66','Group housing, Gurugram',0),('L&T ENERGY','CarbonLite Solutions',1),('INDIABULLS','Pharmacare Limited',1),('L&T','M&M',1)]),
'p1':('COMPLETED PROJECTS',[('NHAI','NH-49, Khandhal, Odisha',1),('L&T','RSP Coke Oven, Rourkela',1),('SIMPLEX','NTPC chimney, Nabinagar',1),('HERO HOMES','Dwarka Expressway, Gurugram',1)])}
for b,(t,r) in R.items():
    save(b+'_h',21.2,3.9,[(t,min(fit(q[0],190,700,21.2*U-190) for q in R.values() if q[0]!='NEW PROJECTS') if b!='p3' else 178,700,WH,0)]); h=(13.3-3.9-.62+13.7+.5)/len(r)-.5; W=lambda k:21.2-.75-(4.75 if k else .3); s1=min([fit(a,min(h*36,158),700,W(k)*U-90) for a,_,k in r]); s2=min([fit(c,min(h*26,104),600,W(k)*U-75) for _,c,k in r]); print(b,s1,s2,'on screen',round(s1*.5),round(s2*.5))
    for i,(a,c,k) in enumerate(r): save(f'{b}_{i}',W(k),h,[(a,s1,700,INK,0),(c,s2,600,SUB,s2*.62)],62)
save('fl_h',21.2,3.9,[('OUR FLEET',190,700,WH,0)])
w0=21.2-.5-11.7*.75-.2; w1=21.2-.5-8.7*4/3-.2
for i,(w,h,a,b,c) in enumerate(((w0,12.7,'ZOOMLION','ZR185H',('Rotary','drilling rig')),(w1,9.7,'SHAKTI','190',('Crawler','drill unit')))):
    m=w*U-110; s=fit(a,170,700,m); q=fit(b,230,700,m); k=min(fit(v,110,600,m) for v in c); save(f'fl_{i}',w,h,[(a,s,700,INK,0),(b,q,700,RED,46),(c[0],k,600,SUB,78),(c[1],k,600,SUB,k*.45)])
# team trays and the vision slab: sizes are given in screen pixels, drawn 2x
U=2
P={'j1':[(['PUSHPENDRA','CHAUDHARY'],['Deputy Project Manager']),(['ABHISHEK','KUMAR SAH'],['Safety Supervisor']),(['NISHANT','CHAUDHARY'],['Engineer']),(['GAGAN'],['Assistant','Billing Engineer'])],
'j2':[(['SEEMA'],['HR Executive']),(['HARPREET KAUR'],['Assistant Executive']),(['ANKUSH DHIMAN'],['Store Incharge']),(['VINOD PASWAN'],['Store Incharge'])]}
for b,(hh) in (('j1',508-322-6),('j2',508-372-6)):
    for i,(nm,ro) in enumerate(P[b]):
        n=100 if len(nm)==2 or b=='j2' else 116; s=min(fit(v,n,700,430*2) for v in nm); r=min(fit(v,74,600,440*2) for v in ro); save(f'{b}_{i}',482,hh,[(v,s,700,WH,s*.30 if k else 0) for k,v in enumerate(nm)]+[(v,r,600,WH,r*(.62 if k==0 else .38)) for k,v in enumerate(ro)])
V=('To be a reliable, preferred','partner for diaphragm walls,','piling, deep foundations,','roads & highways across India.'); s=min(fit(v,110,600,880*2) for v in V); save('vi_0',932,356,[(v,s,600,INK,s*.72 if k else 0) for k,v in enumerate(V)])
V=("Ready to build India's future,",'one foundation at a time.'); s=min(fit(v,120,700,872*2) for v in V); save('vi_1',932,238,[(v,s,700,WH,s*.62 if k else 0) for k,v in enumerate(V)])

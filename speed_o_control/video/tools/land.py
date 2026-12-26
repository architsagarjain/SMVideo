"""Dotted world: land points, with the client's markets separated. land.py countries.geojson out.json"""
import json, sys, numpy as np, cv2
g=json.load(open(sys.argv[1])); K=8
MK={'India','United Arab Emirates','Saudi Arabia','Oman','Qatar','Bahrain','Kuwait','Brazil','United States of America','Germany','France','United Kingdom','Spain','Italy','Netherlands','Belgium','Malaysia','Indonesia','Thailand','Vietnam','Singapore','Philippines','Cambodia','Laos','Myanmar'}
L=np.zeros((180*K,360*K),np.uint8); M=L.copy()
for f in g['features']:
    G=f['geometry']; pr=f['properties']; nm=pr.get('ADMIN') or pr.get('admin') or pr.get('NAME'); ct=pr.get('CONTINENT') or pr.get('continent') or ''
    for poly in ([G['coordinates']] if G['type']=='Polygon' else G['coordinates']):
        r=np.array([q[:2] for q in poly[0]],float); q=np.stack([(r[:,0]+180)*K,(90-r[:,1])*K],1).astype(np.int32)
        cv2.fillPoly(L,[q],1); (nm in MK or ct=='Africa') and cv2.fillPoly(M,[q],1)
REG={'India':1,'United Arab Emirates':2,'Saudi Arabia':2,'Oman':2,'Qatar':2,'Bahrain':2,'Kuwait':2,'Brazil':5,'United States of America':6}
WE={'Germany','France','United Kingdom','Spain','Italy','Netherlands','Belgium'}
R=np.zeros_like(L)
for f in g['features']+json.load(open('../express_cranes/assets/india_official.geojson')).get('features',[]):
    G=f['geometry']; pr=f['properties'] or {}; nm=pr.get('ADMIN') or pr.get('admin') or pr.get('NAME') or 'India'; ct=pr.get('CONTINENT') or pr.get('continent') or ''
    k=3 if ct=='Africa' else REG.get(nm) or (4 if nm in WE else 7 if nm in MK else 1 if not ct else 0)
    if not k: continue
    for poly in ([G['coordinates']] if G['type']=='Polygon' else G['coordinates']):
        r=np.array([q[:2] for q in poly[0]],float); q=np.stack([(r[:,0]+180)*K,(90-r[:,1])*K],1).astype(np.int32); cv2.fillPoly(R,[q],k)
N=['land','india','me','africa','weur','brazil','usa','sea']; out={k:[] for k in N}
for la in np.arange(-56,80,1.25):
    n=max(1,int(360*np.cos(np.radians(la))/1.25))
    for lo in np.linspace(-180,180,n,endpoint=False):
        y,x=int((90-la)*K),int((lo+180)*K)%(360*K)
        if L[y,x] or R[y,x]: out[N[R[y,x]]].append((round(float(lo),2),round(float(la),2)))
json.dump(out,open(sys.argv[2],'w')); print({k:len(v) for k,v in out.items()})

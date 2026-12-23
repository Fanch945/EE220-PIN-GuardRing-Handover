"""Read only construction geometry. Does not execute GeoGebra commands or scripts."""
import ast
import csv
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import re

root=Path(__file__).resolve().parent
with ZipFile(root/'PIN_guard_ring_3D.ggb') as archive:
    xml=ET.fromstring(archive.read("geogebra.xml"))
cmd=next(x for x in (root/'ggb_build_commands.txt').read_text(encoding='utf-8-sig').splitlines() if x.startswith('Execute['))
sides={}
count=0
for c in xml.findall('.//construction/command'):
    name=c.get('name')
    if name not in ('Polygon','Prism'):continue
    params=list(c.find('input').attrib.values())
    obj=c.find('output').get('a0')
    code=(obj+'='+name+'('+','.join(params)+')').replace(' ','')
    if '"'+code+'"' not in cmd.replace(' ',''): raise ValueError('Build command differs: '+code)
    count+=1
    if name=='Polygon':
        points=[ast.literal_eval(p) for p in params]
        x,y,z=map(set,zip(*points))
        if len(x)!=2 or len(y)!=2 or len(z)!=1 or len(set(points))!=4:
            raise ValueError('Expected rectangle')
        sides[obj]=(min(x),max(x),min(y),max(y),min(z))
    else:
        x1,x2,y1,y2,z=sides[params[0]]
        sides[obj]=(x1,x2,y1,y2,z,round(z+float(params[1]),6))
if count!=22:raise ValueError('Expected eleven polygons and prisms')
# Test all open x-y cells, including the corners of the frames.
p={k:v for k,v in sides.items() if k.startswith('s')}
cuts=sorted({0,1.62,1.7,1.8,1.88,2,8,8.12,8.2,8.3,8.38,10}|
            {v for r in p.values() for v in r[:4]})
mid=[(a+b)/2 for a,b in zip(cuts,cuts[1:])]
for x in mid:
    for y in mid:
        names=sorted(k[:2] for k,(l,r,u,v,z,top) in p.items() if l<x<r and u<y<v)
        d=max(abs(x-5),abs(y-5))*500
        target=['s0','sn']
        if d<1500:target.append('sa')
        if 1560<d<1600:target.append('s1')
        if 1650<d<1690:target.append('s2')
        if names!=sorted(target): raise ValueError((x,y,names,target))
for k,r in p.items():
    expected={'s0':(0,1.1),'sn':(-.085,-.005),'sa':(1.11,1.19),
              's1':(1.11,1.31),'s2':(1.11,1.39)}[k[:2]]
    if tuple(r[4:])!=expected:raise ValueError(k)
    print(k, 'x/y (um):',*(round(f*500,5) for f in r[:4]),'display z:',*r[4:])
print(f'PASS: {count} construction commands match text; {len(mid)**2} footprint cells checked. Display heights only.')

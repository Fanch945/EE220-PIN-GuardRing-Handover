"""Read-only checks on the exported numerical tables. Python 3, no extra dependencies."""
from pathlib import Path
from collections import defaultdict
import math, csv, hashlib
d=Path(__file__).resolve().parents[1]/'data'
def rows(name):
 with (d/name).open(encoding='utf-8') as f: return list(csv.DictReader(f))
def check(ok, msg):
 if not ok:raise ValueError(msg)
D=defaultdict(list)
for r in rows('accepted.csv'):
 D[r['case']].append(tuple(float(r[a]) for a in ['Va_V','Va_int_V','Ia_A_um','Vc_V','Vc_int_V','Ic_A_um']))
for r in rows('inputs_sha256.csv'):
 p=d.parent/'cases'/r['input']
 if hashlib.sha256(p.read_bytes()).hexdigest()!=r['input_sha256']:print('Changed input or line endings:',p.name)
for r in rows('runs.csv'):
 q=D[r['case']];check(len(q)==int(r['accepted']) and q[-1][3]==float(r['last_V']),r['case'])
print('Cases / accepted records including zero',len(D),sum(map(len,D.values())))
A=D['baselineBV_0ring']
check(A[:144]==D['H2_box'],'H2 prefix')
check(D['M1x_low']==D['M1x_high'][:20],'M1x prefix')
print('Matched prefixes: H2 144, M1x 20')
P=[(x[3]-x[0],abs(x[-1])) for x in A]
for target in [1e-6,1e-5,1e-4]:
 x,u,y,v=next((x,u,y,v) for (x,u),(y,v) in zip(P,P[1:]) if 0<u<target<=v)
 print(f'{target:g} A/um, log-linear between {x:g} and {y:g} V: {x+(y-x)*math.log(target/u)/math.log(v/u):.4f} V')
I=dict(P)
print('Interpolated |Ic| at 498.57 V (A/um)',I[498]+.57/2*(I[500]-I[498]))
print('Successive increments 496 to 502 V (uA/um)',[round((I[v+2]-I[v])*1e6,6) for v in (496,498,500)])
s=[r for r in rows('newton.csv') if r['case']=='M1x_high']
check(len(s)==83 and sum(r['terminal_table_present']=='1' for r in s)==51,'M1x trials')
check(all(r['terminal_table_present']=='0' and r['iters']=='25' for r in s[-11:]),'last retries')
print('M1x after 76 V, attempted only:',[r['printed_V'] for r in s[-11:]])
C={(int(r['Vc_V']),float(r['y_um'])):(float(r['potential_V']),float(r['E_kV_cm'])) for r in rows('profiles.csv') if r['case']=='M1x_low' and r['cut']=='centre'}
diff=lambda V:C[V,30][0]-C[V,0][0]
print('Delta potential between 0 and 30 um, 5 V / 50 V / change:',diff(5),diff(50),diff(50)-diff(5))
print('E on centre line at 50 V, y=20/24/30 um:',[C[50,y][1] for y in [20,24,30]])
m=rows('mesh50_nodes.csv')
check(len(m)==19032,'node count')
for x0 in [1000,2500,4000]:
 peak=max((float(r['E_kV_cm']),float(r['x_um']),float(r['y_um'])) for r in m if float(r['y_um'])<=5 and abs(float(r['x_um'])-x0)<=(0 if x0==2500 else 20))
 print('Epeak (kV/cm), x, y (um)',peak)
for x in [830,920,1010]:
 ys=[float(r['y_um']) for r in rows('X2_top.csv') if float(r['x_um'])==x and float(r['net_cm3'])<0]
 print(f'Deepest p-type sample at x={x} um: {max(ys)} um')
from collections import Counter
print('v0.5 runtime audit:',dict(Counter(r['stdout_model'] for r in rows('impact_audit.csv') if r['source']=='v0.5')))
a=rows('J3_on_off_50V.csv')
check(len(a)==12168,'J3 matched nodes')
for k in ('E_V_cm','phi_V'):
 print('J3/Joff maximum absolute difference at 50 V',k,max(abs(float(r['selb_'+k])-float(r['off_'+k])) for r in a))
for case in ('J3_box','Joff'):
 print(case,[(r['printed_V'],r['iters'],r['terminal_table_present']) for r in rows('newton.csv')if r['case']==case and float(r['printed_V'])in [50,70,72,74]])
for k,V in [('J3_box',50),('H2_box',274)]:
 L=sorted((float(r['y_um']),float(r['E_kV_cm'])) for r in rows('profiles.csv') if r['case']==k and int(r['Vc_V'])==V and r['cut']=='left' and float(r['y_um'])<=20)
 length=0.0
 for (x,a),(y,b) in zip(L,L[1:]):
  if min(a,b)>=200:length+=y-x
  elif max(a,b)>200:length+=(y-x)*(max(a,b)-200)/abs(a-b)
 print('Length on x=1000 um, y=0..20 um, |E| >= 200 kV/cm (um):',k,V,length)

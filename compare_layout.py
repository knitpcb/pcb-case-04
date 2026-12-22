#!/usr/bin/env python3
"""Offline PCB layout comparison. Python 3.9+, standard library.
Use with the original case ZIP next to this script or with an extracted audit/ dir.
Numbers are placement-only. No routing, signal, cost or timing extrapolation.
"""
import math,json,csv,io,zipfile,sys,hashlib,re,collections,statistics
from pathlib import Path
def load(root):
 root=Path(root)
 if (root/'audit/board.json').exists():
  return lambda name:(root/name).read_bytes()
 zps=sorted(root.glob('PCB-0[4-7]-*-AD.zip')) if root.is_dir() else [root]
 if len(zps)!=1:raise ValueError('Expected exactly one case ZIP. Specify its path.')
 with zipfile.ZipFile(zps[0])as zp:
  if zp.testzip()is not None:raise ValueError('CRC mismatch')
  data={k:zp.read(k) for k in zp.namelist()if k.startswith(('audit/','02-placement/check.json'))}
 return data.__getitem__
def measure(root):
 get=load(root)
 def table(k):
  return list(csv.DictReader(io.StringIO(get('audit/'+k+'.csv').decode('utf-8-sig'))))
 info=json.loads(get('audit/board.json'));n=info['case']
 if n not in (4,5,6,7):raise ValueError('Expected case 04 to 07')
 timed=json.loads(get('02-placement/check.json'))
 def pose(k):
  q=table(k);p={r['ref']:(float(r['x_mm']),float(r['y_mm']),float(r['rotation_deg']),r['side']) for r in q}
  if not len(q)==len(p) or not all((x[3]in ('T','B') and all(math.isfinite(v) for v in x[:3]))for x in p.values()):raise ValueError('Invalid placement')
  return p
 a=pose('original');b=pose('proposal')
 fixed=get('audit/fixed.txt').decode('utf-8-sig').split()
 if set(a)!=set(b) or any(a[r]!=b[r]for r in fixed):raise ValueError('Check the designators and locked set')
 # The CSV frame of case 06 is relative to the upper endpoint of the
 # short vertical edge at lower left. Its Y is 0.01321 mm above the CAD minimum.
 origin_y=info['outline'][0][1] if n==6 else 0.
 nets=collections.defaultdict(list)
 for r in table('original-pads'):
  if r['net'].strip():nets[r['net']].append(r)
 def point(q,cand):
  k=q['ref'];x,y=float(q['x_mm']),float(q['y_mm'])-origin_y
  if not cand:return x,y
  u,v=a[k],b[k]
  if u[3]!='T' or v[3]!='T':raise ValueError('Out of cohort')
  angle=math.radians(v[2]-u[2])
  dx,dy=x-u[0],y-u[1];c,s=math.cos(angle),math.sin(angle)
  return v[0]+c*dx-s*dy, v[1]+s*dx+c*dy
 rows=[];ex=[]
 for key,pts in sorted(nets.items()):
  if len(pts)!=2 or pts[0]['ref']==pts[1]['ref']:continue
  if any(p[x['ref']][3]!='T' for x in pts for p in (a,b)):
   ex.append(key);continue
  A=[point(x,False) for x in pts];B=[point(x,True) for x in pts]
  u,v=math.dist(*A),math.dist(*B)
  rows.append(dict(net=key,a=pts[0]['ref']+'.'+pts[0]['pad'],b=pts[1]['ref']+'.'+pts[1]['pad'],human_mm=u,knit_mm=v,delta_mm=v-u,hx0=A[0][0],hy0=A[0][1],hx1=A[1][0],hy1=A[1][1],kx0=B[0][0],ky0=B[0][1],kx1=B[1][0],ky1=B[1][1]))
 def group(name,cond):
  sample=[r for r in rows if cond(r['net'])]
  h,k=[math.fsum(r[f+'_mm'] for r in sample)for f in ('human','knit')]
  if not sample:raise ValueError('Empty group')
  return dict(what=name,pairs=len(sample),nearer=sum(1 for r in sample if r['delta_mm']<0),farther=sum(1 for r in sample if r['delta_mm']>0),human=h,knit=k,delta=k-h,change_pct=100*(k/h-1))
 total=group('all eligible nets',lambda key:True)
 groups=[total]
 if n==4:
  for pref in ['BUFF_IN','BUFF_OUT']:
   groups.append(group(pref,lambda name:name.startswith(pref)))
  groups.append(group('W5500_CLK',lambda name:name=='W5500_CLK'))
 elif n==5:
  for key in ['NetD2_1','NetD6_1']:groups.append(group(key,lambda name:name==key))
  groups.append(group('without NetD2_1 (diagnostic only)',lambda name:name!='NetD2_1'))
 elif n==6:
  groups.extend([group('OUT1-4_STEP',lambda name:re.fullmatch('OUT[1-4]_STEP',name)),group('R40 + R41',lambda name:name in ('NetR40_1','NetR41_1'))])
 elif n==7:
  for k in ['C_IN','NetU1_']:groups.append(group(k,lambda name:name.startswith(k)))
  groups.append(group('C_IN6N_4',lambda name:name=='C_IN6N_4'))
 # Whole-board secondary statistic using component origins. All named nets
 # joining at least two distinct footprints; no within-package pad offsets.
 netrefs={key:sorted({r['ref']for r in pts}) for key,pts in nets.items()}
 netrefs={key:r for key,r in netrefs.items()if len(r)>1}
 def span(ps,refs):
  return sum(max(ps[r][i]for r in refs)-min(ps[r][i]for r in refs)for i in (0,1))
 comps=[dict(net=k,refs=len(rr),human_mm=span(a,rr),knit_mm=span(b,rr))for k,rr in sorted(netrefs.items())]
 oh,ok=[math.fsum(row[name+'_mm']for row in comps)for name in ('human','knit')]
 out=dict(case=n,board=info['board'],placements=len(a),fixed_count=len(fixed),fixed=fixed,seconds=timed['seconds'],manual_top=sum(1 for k in a if a[k][3]=='T'),knit_top=sum(1 for k in b if b[k][3]=='T'),manual_bottom=sorted(k for k in a if a[k][3]=='B'),knit_bottom=sorted(k for k in a if b[k][3]=='B'),changed_face=sorted(k for k in a if a[k][3]!=b[k][3]),origin_shift_y=origin_y,excluded_two_pad_nets=ex,groups=groups,span=dict(nets=len(netrefs),human=oh,knit=ok,delta=ok-oh,change_pct=100*(ok/oh-1)))
 if out['knit_top']!=timed['top']or len(out['knit_bottom'])!=timed['bottom']:raise ValueError('Side count mismatch')
 return out,rows,comps
def export(root,out):
 out=Path(out);out.mkdir(exist_ok=True,parents=True)
 s,d,full=measure(root)
 for name,r in [('pairs.csv',d),('all-net-spans.csv',full),('groups.csv',s['groups'])]:
  with (out/name).open('w',encoding='utf-8-sig',newline='')as f:
   wr=csv.DictWriter(f,list(r[0]));wr.writeheader()
   for row in r:wr.writerow({k:(format(v,'.6f')if isinstance(v,float)else v)for k,v in row.items()})
 (out/'summary.json').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n','utf8')
 print(s['board'],s['placements'],'records,',s['fixed_count'],'locked. Single placement run',s['seconds'],'s.')
 print('Top / bottom     Human:',s['manual_top'],'/',len(s['manual_bottom']),'    Knit:',s['knit_top'],'/',len(s['knit_bottom']))
 for g in s['groups']:
  print('{what}   {pairs} pairs   Human {human:.2f} mm   Knit {knit:.2f} mm   {change_pct:+.2f}%   {nearer} closer / {farther} farther'.format(**g))
 print('Whole board, footprint-origin spans only. {nets} networks, {human:.2f} -> {knit:.2f} mm ({change_pct:+.2f}%).'.format(**s['span']))
 return s,d,full
if __name__=='__main__':
 base=Path(__file__).resolve().parent
 export(sys.argv[1]if len(sys.argv)>1 else base,sys.argv[2]if len(sys.argv)>2 else base/'recalculated')


#!/usr/bin/env python3
"""Offline engineering checks for Knit PCB cases 04-08. Python 3.8+, stdlib only.
Run from the extracted kit, or run next to the unmodified kit ZIP.
Recomputes results from the CSV exports. This is not an Altium parser or DRC.
"""
from pathlib import Path, PurePosixPath
import csv, io, zipfile, hashlib, json, math, re, sys
base = Path(__file__).resolve().parent

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def manifest(blob):
    pairs = [s.split('  ',1) for s in blob.decode('utf-8-sig').splitlines() if s]
    for h, p in pairs:
        check(re.fullmatch('[a-f0-9]{64}', h) and not PurePosixPath(p).is_absolute()
              and '..' not in PurePosixPath(p).parts and ':' not in p and '\\' not in p, 'Bad checksum row')
    check(len(pairs)==len(set(p for h,p in pairs))>0,'Empty or duplicate manifest entries')
    return {p:h for h,p in pairs}

def run():
    external = manifest((base/'SHA256SUMS.txt').read_bytes())
    if len(external)==1 and next(iter(external)).endswith('.zip'):
        key=next(iter(external))
        payload=(base/key).read_bytes()
        check(sha(payload)==external[key], 'ZIP digest changed')
        with zipfile.ZipFile(io.BytesIO(payload)) as z:
            check(z.testzip() is None and len(z.namelist())==len(set(z.namelist())), 'Damaged or duplicate ZIP entries')
            records=manifest(z.read('SHA256SUMS.txt'))
            check(set(records)|{'SHA256SUMS.txt'}==set(z.namelist()), 'Unexpected ZIP contents')
            data={p:z.read(p) for p in records}
    else:
        records=external
        data={p:(base/p).read_bytes() for p in records}
    for p,h in records.items():
        check(sha(data[p])==h,'Digest changed: '+p)
    projects=[p for p in data if p.lower().endswith('.prjpcb')]
    for p in projects:
        docs=re.findall(rb'(?im)^DocumentPath=([^\r\n]+)', data[p])
        check(docs and any(k.lower().endswith(b'.pcbdoc') for k in docs),'No board in '+p)
        for v in docs:
            f=v.decode('gbk','replace').replace('\\','/')
            key=str(PurePosixPath(p).parent/f)
            check(key in data, 'Missing project document: '+key)
    for p,v in data.items():
        if p.lower().endswith(('.schdoc','.pcbdoc','.schlib','.pcblib')):
            check(v[:8]==bytes.fromhex('d0cf11e0a1b11ae1'),'OLE signature: '+p)
    def rows(name):
        return list(csv.DictReader(io.StringIO(data['audit/'+name+'.csv'].decode('utf-8-sig'))))
    def pos(name):
        raw=rows(name)
        d={p['ref']:(float(p['x_mm']),float(p['y_mm']),float(p['rotation_deg']),p['side']) for p in raw}
        check(len(raw)==len(d) and all(x[-1] in ('T','B') and all(math.isfinite(v) for v in x[:3]) for x in d.values()), name+' table')
        return d
    def pads(name):
        return {(p['ref'],p['pad']):p for p in rows(name+'-pads')}
    def net(p,ref,k):
        return p.get((ref,str(k)),{}).get('net','')
    def xy(p):
        return (float(p['x_mm']),float(p['y_mm']))
    def eq(x,y,epsilon=.00051):
        check(abs(float(x)-float(y))<=epsilon,'Measurement mismatch: %s / %s'%(x,y))
    def dist(p,k,q):
        return math.dist(p[k][:2],p[q][:2])
    c=json.loads(data['audit/board.json'].decode())
    n=c['case']
    a,b=pos('original'),pos('proposal' if n<8 else 'revised')
    m=rows('measurements')
    u=pads('original')
    check(len(projects)==(1 if n<8 else 2),'Project count')
    check((len(a),len(b))=={4:(205,205),5:(121,121),6:(96,96),7:(183,183),8:(314,286)}[n],'Placement count')
    print('Case %02d | %s | %d file digests | %d AD projects'%(n,c['board'],len(records),len(projects)))
    if n<8:
        fixed=data['audit/fixed.txt'].decode().splitlines()
        check(len(fixed)=={4:7,5:15,6:9,7:19}[n] and all(a[k]==b[k] for k in fixed),'Fixed set changed')
        p=json.loads(data['02-placement/poses.json'].decode())
        check(set(p)==set(a)==set(b),'Designator mismatch')
        for k,v in p.items():
            check(tuple(v[:3])+('B' if v[3] else 'T',)==b[k],'Pose export: '+k)
        report=json.loads(data['02-placement/check.json'].decode())
        bot=lambda x:{r for r,v in x.items() if v[3]=='B'}
        check((len(bot(a)),len(bot(b)))=={4:(4,0),5:(4,4),6:(0,17),7:(0,35)}[n],'Side count')
        check(report['bottom']==len(bot(b)) and report['top']==len(b)-len(bot(b)),'Report mismatch')
        print('%d placed | %d fixed | %d on back | %.1f s reported'%(len(b),len(fixed),len(bot(b)),report['seconds']))
    if n==4:
        check(len(m)==20,'Missing outputs')
        dx=[]
        for i,row in enumerate(m,1):
            r,j,k=row['relay'],row['output_connector'],row['pad']
            check(net(u,r,5)==net(u,j,k)==row['net']=='LOAD'+str(i),'Relay net')
            check(a[j]==b[j] and a[r][2:]==b[r][2:],'Rotation, side or reference changed')
            old=xy(u[r,'5'])[0]-xy(u[j,k])[0]
            new=old+b[r][0]-a[r][0]
            eq(old,row['original_dx_mm'])
            eq(new,row['proposal_dx_mm'])
            if 11<=i<=15:
                dx.append(new)
                if i>11:
                    eq(b[r][0]-b['K'+str(499+i)][0],10.16)
                    eq(xy(u[j,k])[0]-xy(u[j,str(int(k)-2)])[0],10.16)
        eq(m[10]['original_dx_mm'],.48101)
        for x in dx: eq(x,9.6753)
        print('LOAD11-15 | X pitch 10.16 mm | signed X offsets:', ' '.join('%.4f'%x for x in dx))
    elif n==5:
        check(bot(a)==bot(b)=={'H5','H6','H7','H8'} and len(m)==4,'Expected four standoffs')
        fp={r['ref_from_position_table']:r['footprint'] for r in rows('footprints')}
        for j,row in enumerate(m,1):
            t,d='H'+str(j),'H'+str(j+4)
            check(a[t][:2]==a[d][:2] and fp[d]=='Keystone_1902C' and not any(r==d for r,p in u),'Hardware pair')
            check(row['bottom_ref']==d and row['bottom_pads']=='0' and row['top_ref']==t,'Board report')
            eq(u[t,'1']['hole_mm'],3.2)
        print('4 coincident XY pairs | 3.2 mm drills | zero pads on H5-H8')
    elif n==6:
        check(len(m)==2 and b['U3'][3]=='T' and b['U4'][3]=='B','Driver sides')
        for row in m:
            k=row['capacitor']
            check(k in bot(b) and net(u,'U4',12)==net(u,k,1)=='PVDD' and net(u,k,2)=='GND','Power net')
            eq(dist(a,'U4',k),row['original_origin_mm'])
            eq(dist(b,'U4',k),row['proposal_origin_mm'])
            d=math.dist(xy(u['U4','12']),xy(u[k,'1']))
            eq(d,row['original_pad_mm'])
            print('%s | origin %.3f -> %.3f mm | original pad centers %.3f mm'%(k,dist(a,'U4',k),dist(b,'U4',k),d))
    elif n==7:
        check(len(m)==16,'Input count')
        top=[]
        for i,row in enumerate(m,1):
            r,q='R'+str(i),'C'+str(i)
            pol='P' if i%2 else 'N'
            target='IN%d%s_1'%((i+1)//2,pol)
            check(net(u,'U3',17-i)==net(u,r,1)==net(u,q,2 if i%2 else 1)==target==row['net'],'Input net '+target)
            check((row['R_side'],row['C_side'])==(b[r][3],b[q][3]) and q in bot(b),'Input sides')
            eq(dist(a,r,q),row['original_xy_mm'])
            eq(dist(b,r,q),row['proposal_xy_mm'])
            if r not in bot(b):top.append(r)
        check(top==['R2','R9'],'Top inputs')
        print('16 input nets | split channels 1 and 5 | R2 and R9 on top')
    else:
        v=pads('revised')
        for k in ['HOLE1','HOLE2','HOLE3','HOLE4','U13','U5','J17']:
            check(a[k]==b[k],k+' moved')
        check('U20' not in a and 'U20' in b,'Second SIM')
        for row in m:
            check([net(x,row['ref'],row['pin']) for x in (u,v)]==[row['before'],row['after']],'Net table '+row['ref'])
        for pad,q,name in [(12,'A4','SDA'),(13,'A5','SCL')]:
            check(net(u,'J17',pad)==net(u,'U5',q)==net(v,'U5',q)=='I2C0_'+name,'Old camera bus')
            check(net(v,'J17',pad)=='I2C2_'+name,'New camera bus')
        for rows_by_pad in (u,v):
            check(net(rows_by_pad,'U12','C3')==net(rows_by_pad,'U13',6)==net(rows_by_pad,'U10',13)=='USIM_CLK','First SIM clock')
        for k,t,w in [(6,62,'CLK'),(7,63,'RST'),(2,64,'DATA'),(3,64,'DATA'),(8,65,'VDD')]:
            check(net(v,'U20',k)==net(v,'U10',t)=='USIM2_'+w,'Second SIM net '+w)
        print('4 mounting points | U20.6 to U10.62 | J17.12/13 I2C0 -> I2C2 | U5 unchanged')
    print('PASS | File integrity and exported measurements only. Review in CAD before manufacture.')

if __name__=='__main__':
    run()


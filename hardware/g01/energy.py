"""P04 qualification and paired windows with explicit graph hashes."""
from pathlib import Path
import csv,sys,hashlib,re,math
from streams import write
from collections import defaultdict
def read(f):return list(csv.DictReader(open(f)))
def negative(raw,c,p):
    from validate import check
    check(raw,c,p,33,'run')
    for data,a,b,k in [(raw.replace(b'1 ps',b'1 ns'),c,p,33),(raw,c,p-1,33),(raw,c-1,p,33),
                       (raw,c,p,32),(raw.replace(f'(TC {2*c})'.encode(),f'(TC {2*c-1})'.encode()),c,p,33)]:
        try:check(data,a,b,k,'run')
        except AssertionError:continue
        raise AssertionError('missed activity mutation')
def audit_tag(root,tag):
    import report,audit
    trace=root/'main'/tag;power=root/'power'/tag
    key=re.search(r'([EN][SH][468][27])',tag)[1]
    h=(trace/'graph.hash').read_text().strip()
    d=root/'routes'/tag.removesuffix('net').removesuffix('timed')
    assert h==hashlib.sha256((d/'graph.json').read_bytes()).hexdigest()
    assert ',MET,' in (d/'result.csv').read_text()
    rows=list(report.process(power,tag,trace))
    checks=[]
    if tag.endswith('net'):
        counts=re.findall(r'Design nets matched = (\d+) of (\d+)',(power/'console').read_text())
        assert int(counts[1][0])<int(counts[1][1])*.1,counts[:2]
    for item in read(trace/'index.csv'):
        k=item['name']
        if k=='leaf311_run':
            negative((trace/(k+'.saif')).read_bytes(),int(item['cycles']),int(item['period_ps']))
        mapped=trace/(k+'.mapped')
        assert hashlib.sha256(mapped.read_bytes()).hexdigest()==item['normalized']
        switch=power/(k+'.switch')
        match,missing,bad,z=audit.audit(mapped,switch)
        assert match and not bad and not z,(tag,k,match,missing,bad,z)
        lines=switch.read_text().splitlines()
        count=lambda pattern:sum(bool(re.search(pattern,l)) and '(S)' in l for l in lines)
        checks.append(dict(tag=tag,hash=h,key=k,agree=match,alias_only=missing,differing=bad,mapped_xz=z,
                           state=count(r'tile/x|^alarm\['),work=count(r'pending|notify|move'),
                           ingress=count(r'^samples\['),sink=count(r'^trip\['),xz_raw=item['xz']))
        assert all(checks[-1][a]>0 for a in ['state','work','ingress','sink'])
    assert len(checks)==(37 if tag.endswith('net') else 12)
    assert len(rows)==len(checks)+(8 if tag.endswith('net') else 0)
    return h,rows,checks
def collect(root,out,keys):
    sys.path.insert(0,str(root/'drivers'))
    import report
    hashes={};records=[];coverage=[]
    for k in keys:
        for alg in ('event','early'):
            for kind in ('net','timed'):
                tag=alg+k+kind
                hashes[tag],rows,checks=audit_tag(root,tag)
                records.extend(rows);coverage.extend(checks)
                print(tag,len(rows),sum(c['agree'] for c in checks),flush=True)
    with open(root/'parsed.csv','w') as f:report.collect(f,records)
    windows=read(root/'parsed.csv')
    for r in windows:
        r['hash']=hashes[r['tag']]
        for k in ('dyn','static','total'):
            energy=int(r['cycles'])*int(r['ps'])*float(r[k+'_mW'])*1e-6
            assert abs(energy-float(r[k+'_nJ']))<1e-5
            if int(r['results']):assert abs(energy/int(r['results'])-float(r[k+'_per']))<1e-6
        if r['window'] not in ['ambient','default']:
            assert float(r['junction_C'])==(60 if r['window'].startswith('hot') else 25)
    write(out/'coverage.csv',coverage);write(out/'windows.csv',windows)
    compare(windows,out)
def compare(windows,out):
    index={(r['tag'],r['window']):r for r in windows}
    groups=defaultdict(list)
    for (tag,name),r in index.items():
        if name=='default':continue
        kind='net' if tag.endswith('net') else 'timed'
        profile=tag[:-len(kind)]
        g=profile[-4:];alg=profile[:-4]
        for axis,other in [('engine','early'+g),('geometry',alg+g[0]+'S4'+g[-1])]:
            if other==profile or (other+kind,name) not in index:continue
            ref=index[other+kind,name]
            assert r['input']==ref['input'] and r['results']==ref['results'] and r['ps']==ref['ps']
            if axis=='engine' or g[:3] in ['NH6','ES4'] or name.startswith(('loss','alternate','ring','hotloss')):
                assert r['output']==ref['output'],(tag,other,name)
            jobs=[name]
            if name.endswith('_run') and not name.startswith('hot'):
                jobs+=['pooled',name[:-7]]
            if name.startswith('hot'):jobs.append(name[:-7])
            for job in jobs:groups[profile,other,axis,kind,job].append((r,ref))
    pairs=[]
    for (a,b,axis,kind,job),group in groups.items():
        x,y=zip(*group)
        def sums(rows):
            total=lambda k:sum(float(r[k]) for r in rows)
            length=total('ns')
            n=int(total('results'))
            obj=dict(cycles=int(total('cycles')),ns=round(length,6),results=n)
            for k in ('dyn','static','total','clock','logic','signal'):
                e=sum(float(r[k+'_mW'])*float(r['ns'])/1000 for r in rows)
                obj[k+'_nJ']=round(e,8)
                obj[k+'_mW']=round(e*1000/length,6)
                obj[k+'_per']=round(e/n,8) if n else ''
            return obj
        i,j=sums(x),sums(y)
        assert i['results']==j['results']
        row=dict(candidate=a,reference=b,hash=x[0]['hash'],ref_hash=y[0]['hash'],axis=axis,kind=kind,job=job,
                 histories=len(group),changed_outputs=sum(p['output']!=q['output'] for p,q in group))
        row.update(i);row.update({'ref_'+k:v for k,v in j.items()})
        row.update(time_ratio=i['ns']/j['ns'],break_even_power=j['ns']/i['ns'],
                   dyn_ratio=i['dyn_nJ']/j['dyn_nJ'],total_ratio=i['total_nJ']/j['total_nJ'],
                   adverse_ratio=(i['total_nJ']+.05*i['dyn_nJ'])/(j['total_nJ']-.05*j['dyn_nJ']),
                   dyn_wins=sum(float(p['dyn_nJ'])<float(q['dyn_nJ']) for p,q in group),
                   total_wins=sum(float(p['total_nJ'])<float(q['total_nJ']) for p,q in group))
        pairs.append(row)
    if pairs:write(out/'pairs.csv',pairs)
if __name__=='__main__':collect(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])

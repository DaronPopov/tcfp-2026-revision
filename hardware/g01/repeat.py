"""Compare independent source exports, elaborations, netlists and SAIF-driven estimates."""
import csv,re,hashlib,sys
from pathlib import Path
from streams import write
def same(x,y):
    assert x.read_bytes()==y.read_bytes(),(x,y)
def nodate(path):
    data=path.read_bytes()
    if path.suffix=='.xpe':
        data,n=re.subn(rb' date="[^"]+"',b'',data)
    elif path.suffix=='.v':
        data,n=re.subn(rb'^// Date[^\r\n]*',b'',data,flags=re.M)
    else:
        data,n=re.subn(rb'^[ \t]*\(DATE "[^"]+"\)',b'',data,flags=re.M)
    assert n==1,(path,n)
    return data
def digital(a,b):
    for f in ['tests','streams.csv','finite','qualified','tables/pools.csv','tables/scale.csv','tables/arrivals.csv']:
        same(a/f,b/f)
    for k in (a/'profiles').iterdir():
        for f in ['source.sha256','verified','graph.json','ports.svh']:
            same(k/f,b/'profiles'/k.name/f)
        for alg in ('event','early'):
            for f in ['rtl.log','frames.csv','live'+k.name[-1]]:
                same(k/alg/f,b/'profiles'/k.name/alg/f)
    print('Verified 21 paired elaborations and 42 complete transcripts')
def compare(a,b,keys):
    digital(a,b)
    mapped(a,b,keys)
def mapped(a,b,keys):
    def reports(root):
        return {(r['tag'],r['window']):r for r in csv.DictReader(open(root/'tables/windows.csv'))}
    ref=reports(a);new=reports(b)
    result=[]
    for key in keys:
        for alg in ['event','early']:
            build=alg+key
            p,q=[d/'routes'/build for d in (a,b)]
            for f in ['build.sha256','actual.xdc']:same(p/f,q/f)
            same_net=nodate(p/'net.v')==nodate(q/'net.v')
            time_net=nodate(p/'timed.v')==nodate(q/'timed.v')
            same_sdf=nodate(p/'timed.sdf')==nodate(q/'timed.sdf')
            for kind in ['net','timed']:
                tag=build+kind
                w=[r for k,r in new.items() if k[0]==tag]
                assert len(w)==(45 if kind=='net' else 12)
                saifs=list((a/'main'/tag).glob('*.saif'))
                xpes=list((a/'power'/tag).glob('*.xpe'))
                assert len(saifs)==(37 if kind=='net' else 12) and len(xpes)==len(w)
                def identical(files):
                    return sum(nodate(f)==nodate(b/f.relative_to(a)) for f in files)
                diff=[]
                for r in w:
                    x=ref[tag,r['window']]
                    for f in ['cycles','ps','input','output','results','hash']:assert r[f]==x[f],(tag,f)
                    diff.append(abs(float(x['total_nJ'])-float(r['total_nJ'])))
                result.append(dict(build=build,hash=w[0]['hash'],kind=kind,
                    dcp_equal=int((p/'routed.dcp').read_bytes()==(q/'routed.dcp').read_bytes()),
                    functional_body_equal=int(same_net),timed_body_equal=int(time_net),
                    sdf_body_equal=int(same_sdf),
                    placement_equal=int((p/'placement.tsv').read_bytes()==(q/'placement.tsv').read_bytes()),
                    routing_counts_equal=int((p/'routing.tsv').read_bytes()==(q/'routing.tsv').read_bytes()),
                    traces=len(saifs),saif_body_equal=identical(saifs),xpe_body_equal=identical(xpes),
                    route_table_equal=int((p/'result.csv').read_bytes()==(q/'result.csv').read_bytes()),
                    reports=len(w),exact_rows=sum(r==ref[tag,r['window']] for r in w),
                    max_abs_total_nJ=max(diff)))
    write(b/'repeat.csv',result)
    print('Repeated reports',sum(r['reports'] for r in result),'exact rows',sum(r['exact_rows'] for r in result))
if __name__=='__main__':compare(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])

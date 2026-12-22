"""Independent guard tests and per-signal SAIF vs interpreted transition checks."""
import sys,re,csv,math
from pathlib import Path
from validate import check
def norm(name):return name.replace('\\','').strip()
def entries(f):
    tree=[];nets={}
    for l in f.read_text().splitlines():
        if '(INSTANCE ' in l:
            i=l.index('(')//3
            tree=tree[:i-1]+[norm(l.split('INSTANCE ')[1])]
        elif '(T0 ' in l:
            key='/'.join(tree[2:]+[norm(l.split(' (T0')[0].strip()[1:])])
            v=tuple(map(int,re.findall(r'T[01XZBC] (\d+)',l)))
            nets[key]=v
    return nets
def audit(trace,report):
    s=entries(trace)
    matches=missing=bad=z=0
    for l in report.read_text().strip().splitlines():
        if '(S)' not in l:continue
        name=l.split(':')[0]
        if name not in s:missing+=1;continue
        lo,hi,x,zz,b,t=s[name];time=lo+hi+x+zz
        if x+zz:
            z+=1;continue
        val=float(l.split('signal rate = ')[1].split()[0])
        if math.isclose(val,t*1e6/time,abs_tol=1e-5,rel_tol=1e-5):matches+=1
        else:bad+=1
    return matches,missing,bad,z
def negative(b):
    raw=(b/'main/event7net/leaf311_run.saif').read_bytes()
    check(raw,197,11765,33,'run')
    for data,c,p,r in [(raw.replace(b'1 ps',b'1 ns'),197,11765,33),(raw,197,11764,33),(raw,196,11765,33),(raw,197,11765,32),(raw.replace(b'(TC 394)',b'(TC 393)'),197,11765,33)]:
        try:check(data,c,p,r,'run')
        except AssertionError:continue
        raise AssertionError('undetected negative control')
if __name__=='__main__':
    b=Path(sys.argv[1]);negative(b)
    w=csv.writer(sys.stdout,lineterminator='\n');w.writerow('tag key agree no_same_name differing mapped_xz'.split())
    for tag in sys.argv[2:]:
        t=b/'main'/tag
        d=b/'power'/('doubleevent7net' if tag=='event7net' else tag)
        if tag.endswith('net'):
            counts=re.findall('Design nets matched = (\\d+) of (\\d+)',(d/'console').read_text())
            assert int(counts[1][0])<int(counts[1][1])*.1
        for line in (t/'jobs').read_text().splitlines():
            k=line.split()[0];w.writerow([tag,k,*audit(t/(k+'.mapped'),d/(k+'.switch'))])

"""Extract XPE supply watts and cross-check milliwatt-resolution human reports."""
from pathlib import Path
import sys,math,csv,re,xml.etree.ElementTree as ET
def fields(rpt):
    d={}
    for l in rpt.splitlines():
        if l.startswith('|') and l.count('|')>=3:
            _,a,b,*_=l.split('|')
            d.setdefault(a.strip(),b.strip())
    return d
def approx(display,val):
    return 0<=val<.00101 if display=='<0.001' else abs(float(display)-val)<.000512
def parse(prefix,n):
    rpt=prefix.with_suffix('.rpt').read_text()
    assert ('xc7a200tfbg484-1' if n==7 else 'xc7a35tcpg236-1') in rpt
    assert 'Design State     : routed' in rpt and 'Process          : typical' in rpt
    d=fields(rpt);xml=ET.parse(prefix.with_suffix('.xpe'))
    assert xml.getroot().get('design')=='p03_live'
    sources=list(xml.iter('SOURCE'))
    def sumrail(key):
        return sum(float(i.get(key))*float(i.get('voltage')) for i in sources)
    dynamic=sumrail('icc');static=sumrail('iccq')
    total=sum(float(i.get('power')) for i in sources)
    clocks=list(xml.iter('CLOCK'))
    clock=sum(float(i.get('power')) for i in clocks)
    logic=sum(float(i.get('power')) for i in xml.iter('LOGIC'))
    signals=sum(float(i.get('sp')) for i in xml.iter('LOGIC'))
    assert len(clocks)==1 and abs(float(clocks[0].get('freq'))-1000/(11.765 if n==7 else 20))<.001
    assert abs(total-dynamic-static)<6e-6 and abs(dynamic-clock-logic-signals)<12e-6
    vals=(dynamic,static,total,clock,logic,signals)
    for k,v in zip(('Dynamic (W)','Device Static (W)','Total On-Chip Power (W)','Clocks','Slice Logic','Signals'),vals):
        assert approx(d[k],v),(prefix,k,d[k],v)
    return vals,d
def switch(f,cycles,period,num,mode,strict):
    data=f.read_text().strip().splitlines()
    nets={s.split(':')[0]:s for s in data}
    sim=sum('(S)' in l for l in data)
    clk=sum('(C)' in l for l in data)
    default=sum('<const' in l for l in data)
    other=[l for l in data if '(S)' not in l and '(C)' not in l and '<const' not in l]
    if strict:
        assert not other,(f,other[:2])
        for k in ('pending','exposed','trip','samples','delta'):
            assert any(l.startswith(k+'[') and '(S)' in l for l in data),(k,f)
        assert any(re.match(r'engine/(site.*tile/)?x(_reg)?\[',l) and '(S)' in l for l in data),f
        for k,tc in [('clk',2*cycles),('rst',0),('valid',2*num),('response',2*num),('take',2*num+{'idle':1,'warm':0,'pace':0}.get(mode,-1))]:
            rate=float(re.search('signal rate = (\\S+)',nets[k])[1])
            assert math.isclose(rate,tc*1e6/(cycles*period),rel_tol=2e-5,abs_tol=1e-6),(f,k,rate,tc)
    return (sim,clk,default,len(other))
def process(path,tag,trace):
    n=int(re.search('[27]',tag)[0])
    idx={r['name']:r for r in csv.DictReader(open(trace/'index.csv'))}
    for f in sorted(path.glob('*.rpt')):
        vals,d=parse(f,n)
        v=f.stem
        key=v.removeprefix('hot') if v not in ['ambient','default'] else 'leaf311_run'
        r=idx[key]
        c,p,num=map(int,[r['cycles'],r['period_ps'],r['responses']])
        coverage=d['Design Nets Matched']
        strict=v!='default' and not tag.endswith('rtl')
        if strict:
            match=re.search(r'(\d+)/(\d+)',coverage)
            assert match and int(match[1])==int(match[2]),(f,coverage)
        a=switch(f.with_suffix('.switch'),c,p,num,key.split('_')[1],strict)
        length=c*p/1000
        def norm(w):return round(w*length/num,8) if num else ''
        yield [tag,v,coverage,d['Confidence Level'],d['Junction Temperature (C)'],*a,c,p,length,num,*[round(w*1000,6) for w in vals],*[round(w*length,8) for w in vals[:3]],*[norm(w) for w in vals[:3]],r['history'],r['outputs']]
def collect(out,rows):
    w=csv.writer(out,lineterminator='\n')
    w.writerow('tag window matched confidence junction_C simulated clock constant other cycles ps ns results dyn_mW static_mW total_mW clock_mW logic_mW signal_mW dyn_nJ static_nJ total_nJ dyn_per static_per total_per input output'.split())
    w.writerows(rows)
if __name__=='__main__':
    b=Path(sys.argv[1])
    result=[]
    for tag in sys.argv[2:]:
        trace=b/'main'/tag.replace('repeat','net')
        path=b/'power'/('doubleevent7net' if tag=='event7net' else tag)
        result.extend(process(path,tag,trace))
    collect(sys.stdout,result)

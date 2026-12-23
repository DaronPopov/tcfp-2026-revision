"""Reparse P03 STA gates and bind each result to the exact implementation."""
from pathlib import Path
import re,sys,csv,subprocess,hashlib,json,collections
from streams import write
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def first(text,pattern):
    return re.search(pattern,text,re.M)[1]
def scan(b,out):
    root=b/'routes'
    rows=[];paths=[];links=[]
    for d in sorted(p for p in root.iterdir() if p.is_dir() and (p/'result.csv').exists()):
        key=d.name[-4:];n=int(key[-1]);src=b/'profiles'/key
        g=json.loads((d/'graph.json').read_text())
        h=sha(d/'graph.json')
        assert h==(src/'verified').read_text().strip()
        for k in ['live.sv','core.sv','ports.svh']:assert sha(d/k)==sha(src/k)
        subprocess.run(['sha256sum','--quiet','-c','build.sha256','mapped.sha256'],check=True,cwd=d)
        read=lambda name:(d/name).read_text(errors='replace')
        row=next(csv.DictReader(open(d/'result.csv')))
        assert d.name==row['build']
        assert 'xc7a35tcpg236-1' in read('net.v') if n==2 else 'xc7a200tfbg484-1' in read('net.v')
        assert 'g01_live' in read('timing.rpt') and '6299465' in read('timing.rpt')
        xdc=read('actual.xdc')
        assert xdc.count('create_clock')==1 and xdc.count('-clock_fall')==4
        for side in ['input','output']:
            for k,v in [('min','0.000'),('max','1.000')]:
                assert f'set_{side}_delay -clock sys -clock_fall -{k} {v}' in xdc
        assert 'Clean' in read('interactions.rpt') and 'Timed' in read('interactions.rpt')
        assert not read('cdc.rpt').split('CDC Report')[-1].strip()
        drc=read('drc.rpt');method=read('method.rpt')
        codes=lambda text:sorted(set(re.findall(r'^\| ([A-Z0-9_]+-\d+)\s+\|',text,re.M)))
        assert codes(drc)==['CFGBVS-1'] and codes(method)==['TIMING-18'],(d,codes(drc),codes(method))
        assert 'Route 35-198' in read('console')
        congest=read('congestion.rpt')
        places={};cells=collections.Counter()
        for line in read('placement.tsv').splitlines():
            name,ref,loc,bel=line.split('\t')
            cells[ref]+=1
            m=re.fullmatch(r'engine/site\[(\d+)\].tile/x_reg',name)
            if m:places[int(m[1])]=tuple(map(int,re.findall(r'\d+',loc)))
        assert len(places)==n*n
        for u,p,v,wrap,r,c in g['arcs']:
            a,e=places[u],places[v]
            links.append(dict(build=d.name,hash=h,u=u,port=p,v=v,wrap=wrap,ranked=r,cyclic=c,
                              sx=a[0],sy=a[1],tx=e[0],ty=e[1],slice_L1=abs(a[0]-e[0])+abs(a[1]-e[1])))
        for report in ['timing','reg_max','reg_min','in_max','in_min','out_max','out_min','pending_reg',
                       'x_reg','delta','trip','response','run_reg','move_reg','epoch','ticks_reg','frame','exposed']:
            if not (d/(report+'.rpt')).exists():continue
            text=read(report+'.rpt')
            for i,s in enumerate(text.split('Slack (')[1:]):
                if 'Data Path Delay:' not in s:continue
                delay=re.search(r'Data Path Delay:\s+([\d.-]+)ns\s+\(logic ([\d.-]+)ns.*?route ([\d.-]+)ns',s)
                if not delay:raise ValueError((d,report,s[:500]))
                paths.append(dict(build=d.name,hash=h,report=report,index=i,
                    slack_ns=first(s,r'\)\s*:\s+([-\d.]+)ns'),
                    start=first(s,r'Source:\s+(\S+)'),end=first(s,r'Destination:\s+(\S+)'),
                    delay_ns=delay[1],logic_ns=delay[2],route_ns=delay[3],
                    levels=first(s,r'Logic Levels:\s+(\d+)')))
        resource=read('usage')
        if not resource:
            # An interrupted supervisor can lose the time receipt while Vivado finishes.
            assert (d/'interruption.txt').is_file() and 'Exiting Vivado' in read('console')
            assert not re.search(r'^(ERROR|CRITICAL WARNING):',read('console'),re.M)
        row.update(hash=h,closure=sha(d/'build.sha256'),dcp=sha(d/'routed.dcp'),xdc=sha(d/'actual.xdc'),
                   sets=first(read('sets.rpt'),r'Total control sets\s+\|\s*(\d+)'),
                   fanout=first(read('fanout.rpt'),r'^\| \S+\s+\|\s+(\d+)\s+\|'),
                   fanout_net=first(read('fanout.rpt'),r'^\| (\S+)\s+\|\s+\d+\s+\|'),
                   lut6=cells['LUT6'],congestion_above5=int('No congestion windows are found above level 5' not in congest),
                   router_regions=int('No router congested regions found' not in congest),
                   peak_kib='' if not resource else first(resource,r'Maximum resident set size \(kbytes\): (\d+)'),
                   elapsed='' if not resource else first(resource,r'm:ss or m:ss\): (\S+)'))
        rows.append(row)
    write(out/'routes.csv',rows);write(out/'paths.csv',paths);write(out/'placement.csv',links)
if __name__=='__main__':scan(*map(Path,sys.argv[1:]))

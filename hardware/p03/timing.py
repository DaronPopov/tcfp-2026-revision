"""Audit stored min/max reports, and check which bits reach vendor netlist pins."""
import csv,sys,re
from pathlib import Path
d=Path(sys.argv[1])
def first(text,pattern):
    return re.search(pattern,text,re.M)[1]
with open(d/'timing.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('build period status setup tns failing hold ths failing_hold LUT FF DSP BRAM nets unused_sample_bits'.split())
    for build in sys.argv[2:]:
        b=d/build
        read=lambda name:(b/name).read_text(errors='replace')
        report=read('timing.rpt')
        usage=read('util.rpt')
        assert 'Design State : Routed' in report and '2025.2' in report
        assert all('checking '+k+' (0)' in report for k in ('no_input_delay','no_output_delay','unconstrained_internal_endpoints','partial_output_delay','partial_input_delay'))
        for c in ('Fast','Slow'):assert re.search(c+r'\s+Yes\s+Yes',report)
        s=report.split('WNS(ns)',1)[1].splitlines()[2].split()
        p=float(first(report,r'^sys\s+\{[^}]+\}\s+([\d.]+)'))
        assert p==(20 if build.endswith('2') or build=='f020' else 11.765)
        route=read('route.rpt')
        total,done,failed=[int(first(route,k+r'\.*\s*:\s*(\d+)')) for k in ('of routable nets','of fully routed nets','of nets with routing errors')]
        assert total==done>0 and not failed
        used=[int(float(first(usage,r'^\| '+k+r'\s*\| *([\d.]+)'))) for k in ('Slice LUTs','Slice Registers','DSPs','Block RAM Tile')]
        met=min(float(s[j]) for j in [0,4,8])>=0 and not any(float(s[j]) for j in (1,2,5,6,9,10))
        missing=0
        if build!='f0':
            assert 'No valid timing exceptions' in read('exceptions.rpt')
            if build.startswith(('event','sweep','early','repeat')):
                n=int(build[-1])
                net=read('net.v')
                connected=set(map(int,re.findall(r'\(samples\[(\d+)\]\)',net)))
                absent=set(range(8*n*n))-connected
                assert absent==set(range(0,8*n*n,8)),(build,absent)
                missing=len(absent)
            for l in read('starts.txt').splitlines():
                assert int(l.split()[-1])==missing,(build,l)
            for l in read('io.txt').splitlines():
                k=l.split()
                if k[0]=='out':assert k[3]==k[5],l
        w.writerow([build,p,'MET' if met else 'FAILED',*s[:3],*s[4:7],*used,total,missing])

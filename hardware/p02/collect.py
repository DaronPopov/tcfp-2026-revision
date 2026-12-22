"""Compact reproducible timing path inventories and trimmed report exports."""
import sys,re,hashlib,csv
from pathlib import Path
d=Path(sys.argv[1])
r=Path('research/p02')
for name in sys.argv[2:]:
    src=d/name
    target=r/name
    target.mkdir(exist_ok=True)
    with open(target/'raw.sha256','w') as seal,open(target/'paths.csv','w') as ff:
        w=csv.writer(ff,lineterminator='\n')
        w.writerow(['report','slack','source','destination','path type','requirement','delay','levels','skew','uncertainty'])
        for f in sorted(src.iterdir()):
            if not f.is_file() or f.suffix not in {'.rpt','.xdc','.dcp','.v','.sdf','.txt'} and f.name!='usage':continue
            print(hashlib.sha256(f.read_bytes()).hexdigest(),f.name,file=seal)
            if f.suffix in {'.dcp','.v','.sdf'}:continue
            t=f.read_text(errors='replace')
            for block in re.split('(?m)^Slack \\(',t)[1:]:
                def val(k):
                    m=re.search('(?m)^  '+k+r'\s*:\s*(.+)',block)
                    return m[1].strip() if m else ''
                w.writerow([f.name,block.split(':',1)[1].split()[0],*[val(k) for k in ['Source','Destination','Path Type','Requirement','Data Path Delay','Logic Levels','Clock Path Skew','Clock Uncertainty']]])
            if f.name=='usage':t='\n'.join(x for x in t.splitlines() if any(k in x for k in ('Elapsed','Maximum resident','Exit status')))
            if f.name=='disabled.rpt':t='\n'.join(t.splitlines()[:18]+[x for x in t.splitlines()[18:] if 'constant' not in x][:20])+f'\n{t.count("constant")} constant arcs\n'
            if f.name=='method.rpt':t='\n'.join(t.splitlines()[:46])
            if f.name=='actual.xdc':t='\n'.join(x for x in t.splitlines() if x.startswith(('set_input_delay','set_output_delay','create_clock','set _xlnx')))
            if f.name not in ('usage','starts.txt','actual.xdc','timing.rpt','retry.rpt','util.rpt','route.rpt','method.rpt','drc.rpt','cdc.rpt','fanout.rpt','reg_max.rpt','reg_min.rpt','clocks.rpt','interactions.rpt','exceptions.rpt','disabled.rpt','io.txt'):continue
            lines=[x.rstrip() for x in t.splitlines() if not x.startswith('| Host')]
            (target/f.name).write_text('\n'.join(lines).strip()+'\n')

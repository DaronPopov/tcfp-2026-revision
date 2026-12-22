"""Generate independently checked P03 testbench windows without touching DUT RTL."""
import csv,sys
from pathlib import Path
import os; root=Path.cwd();os.chdir(sys.argv[5]);n=int(sys.argv[1]); alg=sys.argv[2]; batch=sys.argv[3]; raw=Path(sys.argv[4])
p=20000 if n==2 else 11765
cases='stable one two row all cluster leaf root alternate loss ring'.split()
rows={(int(r['seed']),r['case']):r for r in csv.DictReader(open(root/'research/p03/streams.csv')) if r['alg']==alg and int(r['n'])==n}
f=open(raw/f'live{n}')
groups={}
for key in rows:
    lines=[]
    for i in range(33):
        line=next(f);lines.append(line)
        lines.extend(next(f) for _ in range(int(line.split()[4])))
    groups[key]=''.join(lines)
assert not f.read()
jobs=[(311,'leaf',s) for s in ('run','idle','warm','pace','stall')]
if batch=='full':jobs += [(s,c,'run') for s,c in rows if s!=303 and (s,c)!=(311,'leaf')]
if batch=='timed':jobs += [(313,'leaf','run'),(317,'leaf','run')]+[(311,c,'run') for c in ['stable','all','loss']]
if batch=='short':jobs=jobs[:1]
tb=root.joinpath('hardware/p03/live_test.sv').read_text()
tb=tb[:tb.index('   #150;')]+'''   #150.001;
   f=$fopen("input","r");
   while($fscanf(f,"%d %d %d",mode,limit,offset)==3)begin
     valid=0;take=0;init_req=0;expected=0;ring=0;samples=0;nrow=0;
     reset;tick;tick;
'''+tb[tb.index('   while(nrow'):tb.index('   if(nrow!=1452')]+'''
     if(nrow!=limit)$fatal;
     if(mode==1)repeat(200)tick;
     $display("OK %0d %0d %0t",mode,nrow,$time);
   end
   #10;$display("PASS");$finish;
 end
endmodule
'''
tb=tb.replace('integer f,','integer mode,offset,f,').replace('held=(nrow%37==0)?19:(nrow*13)%4;', '''held=mode==4?(((offset+nrow)%37==0)?19:((offset+nrow)*13)%4):0;''').replace('nrow=nrow+1;', '''nrow=nrow+1;
     if(mode==3)begin if(cycles>=20)$fatal;repeat(19-cycles)tick;end''').replace('if(ready!==1)','if(ready!==1)').replace('     tick;valid=0;', '     $display("PUT %h %d %d",samples,ring,t);tick;valid=0;').replace('     held=','     $display("GOT %h %h %d",exposed,trip,epoch);held=')
Path('bench.sv').write_text(tb.replace('parameter N=2;',f'parameter N={n};'))
with open('input','w') as inp,open('capture.tcl','w') as out,open('jobs','w') as j:
    print('run 150 ns',file=out)
    time=150000
    for seed,c,kind in jobs:
        r=rows[seed,c]; name=f'{c}{seed}_{kind}'
        m=['run','idle','warm','pace','stall'].index(kind)
        lines=groups[seed,c]
        print(m,1 if m==1 else 33,list(rows).index((seed,c))*33,file=inp)
        inp.write(lines if m!=1 else lines.splitlines()[0]+'\n')
        pre=5+(5 if m in [1,2] else 0)
        length=[int(r['service']),200,int(r['service'])-5,660,int(r['stalled'])][m]
        time+=pre*p
        print(name,time,length,p,[33,0,32,33,33][m],file=j)
        print(f'run {pre*p} ps\nopen_saif {name}.saif\nlog_saif [get_objects -r /tb/dut/*]\nrun {length*p} ps\nclose_saif',file=out)
        time+=length*p
    print('run all\nquit',file=out)

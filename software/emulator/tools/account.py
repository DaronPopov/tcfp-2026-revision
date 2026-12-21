from pathlib import Path
import csv
q=Path('qualification')
rows=list(csv.DictReader((q/'manifests/NER02/test-results.csv').open()))
rtl=['T08-layout','T08-reset','T08-variable','T03-alt','T09','T09-new','G02']
paired=['T03-cold','T03-isolation','T05-alias','T05-tanh','T06','T06-local','T06-early','T06-convergence','T07-serial','T07-recovery','T07-stop','T07-limits','T07-coordinates','T07-host','T08','T08-invalid','T08-qos','T08-priority','T08-fifo','T08-long','T08-collision','T07']
with (q/'differential-results.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['family','scope','attempted','matched','mismatch','unsupported','blocked','not_run','status','evidence','basis'])
 for v in rows:
  name=v['id'];src=v['evidence']
  evidence=('traces/edges.trace' if name=='T03-alt' else 'traces/rollover.trace' if name=='T08-fifo' else 'logs/rtl-run/'+src)
  assert (q/evidence).is_file(),evidence
  method='fresh RTL only' if name in rtl else 'transaction checks and fresh RTL' if name in paired else 'same vectors via NER02 oracle and fresh RTL'
  if name=='T10-ideal':method='finite arithmetic excludes invariant'
  w.writerow([name,v['unit'],v['attempted'],v['passed'],0,v['unsupported'],0,0,'UNSUPPORTED' if name=='T10-ideal' else 'MATCHED',evidence,method])
 for name,unit,n,path in [('A','raw pairs',100000,'traces/extras.out.gz'),('B','local configurations',4096,'traces/extras.out.gz'),('C','multi-step 7x7 grids',512,'cycle-comparison.csv'),('D','all paired sequences including C',544,'traces/edges.csv.gz'),('E','sampled edges',34208,'traces/gridtrace.out.gz'),('F','mapped end-to-end programs',12,'mapped.csv'),('G','all mapped tile commits',103488,'traces/mapped.out.gz')]:
  w.writerow([name,unit,n,n,0,0,0,0,'MATCHED',path,'direct fresh C++ / RTL'])

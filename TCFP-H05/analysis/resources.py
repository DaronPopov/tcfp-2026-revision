import csv,re
from pathlib import Path
def metrics(p,stage):
 def text(r):return (p/(r+'.rpt')).read_text()
 def used(x):return float(re.search(r'^\| '+x+r'[*]? +\|\s*([\d.]+)',text(stage),re.M)[1])
 cells=[used(x) for x in ['Slice LUTs','Slice Registers','DSPs','Block RAM Tile','BUFGCTRL','PLLE2_ADV']]
 if stage=='synth':return cells+['']*7
 t=list(map(float,text('signed').split('WNS(ns)',1)[1].splitlines()[2].split()))
 return cells+[used('Slice'),*[int(re.search(x+r'.*?:\s*(\d+)',text('nets'))[1]) for x in ['fully routed nets','nets with routing errors']],*[t[i] for i in (0,1,4,5)]]
with open('analysis/resources.csv','w') as f:
 w=csv.writer(f);w.writerow('profile stage LUT FF DSP BRAM BUFG PLL slices routed routing_errors setup TNS hold THS'.split())
 for key,path in [('H01','h01/release'),('H02','h02/release'),('H03-R','h03/R1'),('H04-R','h04/R1'),('D1','h04/D1'),('H04-R2','h04-r2/R1'),('H05-R','h05/R1'),('H05-C','h05-c/R1')]:
  for stage in ['synth','final']:
   w.writerow([key,stage,*metrics(Path.home()/('.cache/tcfp-'+path),stage)])

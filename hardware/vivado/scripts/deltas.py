"""Compare generated NER-01 and NER-02 stimuli and count output changes."""
from pathlib import Path
import csv,sys
old,new=map(Path,sys.argv[1:])
out=csv.writer(sys.stdout)
out.writerow(['stream','inputs_unchanged','rows_expected_changed','reason'])
for group,name,n,reason in [
 ('qualify','arith',2,'D04 wide subtract and D05 signed grid'),
 ('qualify','lut',2,'D05 literal sine and tanh clipping'),
 ('qualify','local',13,'D03 current operands D04 magnitudes D05 shaping'),
 ('extended','cross',13,'D03 retire historical lag D04 arithmetic D05 shaping'),
 ('qualify','couple',9,'D05 signed grid and tanh (current snapshot already intended)'),
 ('affine','affine.in',11,'D04 arithmetic'),
 *[('qualify','grid'+str(k),4,'weights plus initial and expected states') for k in [1,2,3,7]]]:
 prior=(old/group/name).read_text().splitlines()
 after=(new/name).read_text().splitlines()
 changed=0
 for i,row in enumerate(prior):
  x,y=row.split(),after[i].split()
  assert x[:n]==y[:n],(name,i,x,y)
  changed+=x[n:]!=y[n:]
 out.writerow([name,len(prior),changed,reason])

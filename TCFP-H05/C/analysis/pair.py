from pathlib import Path as P
import csv,json,collections,hashlib
def group(p):
 d=collections.defaultdict(list)
 for r in map(json.loads,P(p).open()):
  if r.get('sample',0)>0 and r.get('packet',9)<6:d[r['sample']].append((r['packet'],r.get('tx'),r.get('rx')))
 return list(d.values())
def rows(p):return list(csv.DictReader(P(p).open()))
base=P.home()/'TCFP-H04/R2/diagnostic'
old=rows(base/'analysis/comparison.csv')
new=[r for r in rows('analysis/paired.csv') if r['stratum']=='replay']
assert len(old)==len(new)==1632
packets=group('physical/raw/replay.jsonl')
assert packets==group(base/'raw/replay.jsonl')
print('matched ordinary records',len(packets),'distinct',len(set(map(tuple,packets))))
with open('analysis/comparison.csv','w') as f:
 w=csv.writer(f);w.writerow('fixture family commands H02 H04_R2_diagnostic H03_C_sim measured model'.split())
 for a,b in zip(old,new,strict=True):
  assert a['fixture']==b['fixture'] and a['commands']==b['retirements'] and b['span']==b['predicted']
  w.writerow([b['fixture'],b['family'],b['retirements'],a['H02_phys'],a['R2_phys'],a['H03C_sim'],b['span'],b['predicted']])

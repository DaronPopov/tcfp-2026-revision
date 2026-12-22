from collections import Counter
from pathlib import Path
import csv,hashlib
with open('analysis/bursts.csv','w') as out:
 w=csv.writer(out)
 w.writerow(['capture','count','sha256','distinct','leading_zeros','period_last_1024_excluding_last','histogram'])
 for p in sorted(Path('.').glob('**/*.bin')):
  a=p.read_bytes()
  if not a: continue
  s=a[-1025:-1]
  period=next((i for i in range(1,257) if s[i:]==s[:-i]),None)
  w.writerow([p,len(a),hashlib.sha256(a).hexdigest(),len(set(a)),len(a)-len(a.lstrip(b'\0')),period,' '.join(f'{k:02x}={v}' for k,v in sorted(Counter(a).items()))])

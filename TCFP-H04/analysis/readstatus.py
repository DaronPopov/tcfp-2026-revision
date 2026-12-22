from pathlib import Path
import json,sys
for f in sorted(Path(sys.argv[1]).glob('*.jsonl')):
 rows=list(map(json.loads,f.open()))
 for obj in rows:
  if obj.get('tx')=='76':pending=True
  elif obj.get('packet')==118 and obj.get('rx'):
   s=int(obj['rx'],16)
   print(f.name,hex(s),dict(zip('armed exhausted terminal usable nonzero rst'.split(),[(s>>i)&1 for i in range(21,15,-1)])),s&16383)
 print(f.name,rows[-1].get('passed'),rows[-1].get('failure'))

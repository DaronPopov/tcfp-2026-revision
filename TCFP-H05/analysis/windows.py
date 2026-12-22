import json,collections,sys
from pathlib import Path
for a in sys.argv[1:]:
 p=Path(a)
 rows=list(map(json.loads,p.open()))
 raw=p.with_suffix('.bin').read_bytes()
 chunks=[r for r in rows if 'read' in r and r['rx']]
 assert raw==b''.join(bytes.fromhex(r['rx']) for r in chunks)
 print(a,len(raw),collections.Counter(raw).most_common(6))
 if chunks:
  print('first/last',chunks[0]['utc'],chunks[-1]['utc'])
  for r in rows:
   if '-m' in r.get('command',[]):print('load offsets ms',*[round((x['end']-r['ns'])/1e6,3) for x in [chunks[0],chunks[-1]]])
 print([r.get('stage') for r in rows if 'stage'in r])

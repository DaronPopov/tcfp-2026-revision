"""Check XSim evidence against RTL activity records. Preserve compact run receipts."""
from pathlib import Path
import hashlib,sys
d,v=map(Path,sys.argv[1:3])
for entry in sys.argv[3:]:
    build,variant,kind=entry.split(':')
    p=d/build/kind/'xsim.log'
    def lines(f):return [l for l in f.read_text().splitlines() if l.startswith('P ')]
    rows=lines(p)
    assert len(rows)==999 and rows==lines(v/(variant+'.log')),entry
    assert 'PASS' in p.read_text().splitlines()
    print(entry,len(rows),hashlib.sha256(('\n'.join(rows)+'\n').encode()).hexdigest(),hashlib.sha256((d/build/(kind+'.v')).read_bytes()).hexdigest())

"""Generate an inventory from current flat namespaces and check Lean output."""
from pathlib import Path
import re,sys
names=[]
for f in sorted(Path('TCFPFormal').glob('*.lean')):
    ns=''
    src=f.read_text()
    if re.search(r'\b(sorry|sorryAx|admit|axiom|unsafe|native_decide)\b',src):
        raise SystemExit(f'Inspect proof source {f}')
    for line in src.splitlines():
        if line.startswith('namespace '):
            assert not ns
            ns=line.split()[1]+'.'
        elif line.startswith('end '):
            assert ns==line.split()[1]+'.'
            ns=''
        elif line.startswith('theorem '):
            names.append(ns+line.split()[1])
    assert not ns
assert len(names)==len(set(names))==54
if len(sys.argv)==1:
    print('import Bounds')
    for n in names:
        print('#print axioms',n)
else:
    log=Path(sys.argv[1]).read_text()
    assert 'warning:' not in log and 'error:' not in log
    rows=re.findall(r"'([^']+)' depends on axioms: \[(.*?)\]",log)
    assert sorted(n for n,_ in rows)==sorted(names)
    for n,raw in rows:
        deps=set(raw.split(', '))
        assert deps <= {'propext','Classical.choice','Quot.sound','Lean.ofReduceBool'},(n,deps)
        print(n,'native' if 'Lean.ofReduceBool' in deps else 'standard',raw)

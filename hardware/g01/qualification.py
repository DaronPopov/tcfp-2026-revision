"""Cross-check disjoint proof scopes and nonvacuity witnesses."""
from pathlib import Path
import sys,re,hashlib,csv
root=Path(sys.argv[1])
log=(root/'formal.log').read_text()
assert log.count('SUCCESS!')==11 and log.count('SAT solving finished - model found:')==10
assert (root/'formal/axioms').read_bytes()==Path('research/g01/axioms.txt').read_bytes()
assert (root/'replay').read_text().endswith('VERIFIED\n')
for key in ['ES42','NS42','NH62','NS82','NH82']:
    for alg in ['event','early']:
        cover=(root/'formal'/f'{key}{alg}.cover').read_text()
        values={(int(t),sig):int(v) for t,sig,v in re.findall(r'^\s+(\d+)\s+\\(\w+)\s+(\d+)\s+',cover,re.M)}
        for t in (3,8,19,30,33):
            assert values[t,'ready']==values[t,'valid']==1
        assert values[11,'move']==1
        assert values[12,'move']==(4 if key=='ES42' else 6 if key=='NS42' else 14)
        assert values[17,'response'] and not values[17,'take'] and values[18,'take']
        assert values[18,'exposed']==(5 if key=='ES42' else 15)
        assert values[29,'response'] and values[29,'cleared'] and not values[29,'exposed']
        assert values[31,'rst'] and not values[32,'response'] and values[37,'response']
        print(key,alg,'move',values[12,'move'],'response',values[18,'exposed'],'clear and restart')
for p in sorted((root/'profiles').iterdir()):
    h=hashlib.sha256((p/'graph.json').read_bytes()).hexdigest()
    assert h==(p/'verified').read_text().strip()
    for alg in ['event','early']:
        assert f'{p.name} {h} {alg} 1452 PASS' in (root/'tests').read_text()
        if p.name[-1]!='8' and (p.name[0]=='N' or p.name.startswith('ES4')):
            assert f'PASS {p.name} {h}' in (root/'pins'/(p.name+alg)/'log').read_text()
print('PASS proof schedules, directional cover, matched response, reset, pin tests and complete replay')

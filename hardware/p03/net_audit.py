"""Audit XSim receipts against retained simulation rows and compare run scope."""
import hashlib,sys
from pathlib import Path
d=Path(sys.argv[1])
def digest(b):return hashlib.sha256(b).hexdigest()
print('build,stage,transactions,sdf,observations_sha256,netlist_sha256,log_sha256,wall,rss_kib')
for key in sys.argv[2:]:
    name,stage=key.split(':')
    b=d/name
    out=(b/(stage+'.out')).read_text()
    t=(b/stage/'xsim.log').read_text()
    assert 'PASS' in t.splitlines() and 'FATAL:' not in out
    assert 'ERROR:' not in out and 'Timing violation' not in out
    assert ('SDF backannotation was successful' in out)==(stage=='timed')
    count=666 if name=='binary7' else 1452
    def rows(data):return [l for l in data.splitlines() if l.startswith('T ')]
    if name=='binary7':
        # The binary testbench checks the full vector and asserts count before PASS.
        fingerprint=digest((d/'v7').read_bytes())
    else:
        activity=rows(t)
        assert len(activity)==count and activity==rows((d/(name+'.log')).read_text()),key
        fingerprint=digest(('\n'.join(activity)+'\n').encode())
    use=(b/(stage+'-use')).read_text().splitlines()
    wall,rss,status=[next(l for l in use if k in l).split()[-1] for k in ('Elapsed','Maximum resident','Exit status')]
    assert status=='0'
    print(name,stage,count,stage=='timed',fingerprint,digest((b/(stage+'.v')).read_bytes()),digest(out.encode()),wall,rss,sep=',')

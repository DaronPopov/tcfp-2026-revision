"""Bind routed functional and delay-replay telemetry to the RTL bench, cycle by cycle."""
import sys,csv,hashlib
from pathlib import Path
from streams import write
def scan(root,keys,kinds=('net','timed')):
    rows=[]
    for key in keys:
        for alg in ['event','early']:
            p=root/'profiles'/key
            h=hashlib.sha256((p/'graph.json').read_bytes()).hexdigest()
            def counters(path):
                return [list(map(int,s.split()[1:])) for s in path.read_text().splitlines() if s.startswith('T ')]
            ref=counters(p/alg/'rtl.log')
            for kind in kinds:
                tag=alg+key+kind
                d=root/'main'/tag
                assert h==(d/'graph.hash').read_text().strip()
                obs=iter(counters(d/'xsim.log'))
                indices=iter(csv.DictReader(open(d/'index.csv')))
                f=open(d/'input')
                for item in indices:
                    mode,length,offset=map(int,next(f).split())
                    for t in range(length):
                        line=next(f)
                        for _ in range(int(line.split()[4])):next(f)
                        actual=next(obs)
                        wanted=ref[t+offset].copy()
                        wanted[0]=t
                        if mode!=4:wanted[-1]=0
                        assert actual==wanted,(tag,item['name'],actual,wanted)
                    rows.append(dict(tag=tag,hash=h,window=item['name'],frames=length,offset=offset,
                                     history=item['history'],output=item['outputs']))
                assert not f.read() and next(obs,None) is None
    write(root/'tables/pins.csv',rows)
if __name__=='__main__':scan(Path(sys.argv[1]),sys.argv[2:])

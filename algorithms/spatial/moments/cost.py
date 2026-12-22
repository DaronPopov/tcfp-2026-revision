"""All duration columns in microseconds. No actual link or FPGA timings."""
import csv,json,sys
from statistics import median
from pathlib import Path
root=Path('research/moments')
samples={}
for name,mode,batch,*ns in csv.reader((root/'host.csv').read_text().splitlines()):
    samples[name,mode]=[int(v)/int(batch)/1000 for v in ns]
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('case side mode K bytes tx raw_us cpu_build_us query_us host_us native_us wire_us cpu_total_us zero_us projected_us guard_us'.split())
for j in map(json.loads,(root/'study.jsonl').read_text().splitlines()):
    name,n,r=j['name'],j['n'],j['route']
    def mid(key): return median(samples[name,key])
    b=j['request']+j['reply']
    tx=j['transactions']
    native=j['busy']*(20 if n==2 else 11.765)/1000
    wire=b*1e7/(115200 if n==2 else 1e9/11.765/109)
    for k in (1,8,64,256):
        q=mid('query'+str(k))
        cpu=mid('cpu')
        host=mid(r+str(n))
        zero=host+native+q
        w.writerow([name,n,r,k,b,tx]+[round(v,4) for v in
                    (mid('raw'+str(k)),cpu,q,host,native,wire,cpu+q,zero,
                     zero+wire,zero+wire+tx*1000)])

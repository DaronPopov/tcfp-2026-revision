"""Separate observation payload, parallel pins and hypothetical serialized service."""
from pathlib import Path
import csv,sys
r=Path('research/p02')
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow('side job cadence variant period_ns scenario busy_ns service_ns reference_ns ref_period_ns init_bits input_bits phase_bits min_wire_ns_1Gbps projected_ns_1Gbps Mversions_s Mobservations_s'.split())
def records(f):return list(csv.DictReader(open(f)))
for e in records(r/'summary.csv'):
    if e['seed']!='828':continue
    n=int(e['side']);k=e['variant'];cnt=16//int(e['cadence'])
    cpu=min(float(f['cpu_ns']) for where in ['cpu','repeat'] for f in records(r/where/'cost.csv') if all(f[h]==e[h] for h in ['side','seed','cadence','job']))
    C=int(e['service'])
    for p in ([20.] if n==2 else [11.765,14.]):
        request=34*n*n+12
        # 8 epoch, error, configured, cleared, and 8 ticks on every completion
        phase=cnt*32*n*n
        bits=16*(request+19)+phase
        out.writerow([n,e['job'],e['cadence'],k,p,'routed OOC' if (n==2 or k=='B2' and p==11.765) else 'sensitivity',round(int(e['busy'])*p,4),round(C*p,4),cpu,round(cpu/C,4),request,request*16,phase,bits,round(bits+C*p,4),round(16000/(C*p),5),round(cnt*1000/(C*p),5)])

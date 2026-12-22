"""Per-version device ledger. Cold initialization and event 0 are one version."""
from measure import *
import csv
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('side job seed cadence version replacements changed_inputs cone phase_changes depth reset load_sites commands full_commands receipts issue busy request reply tx useful wire_us model_device_us'.split())
for n,k,seed,cad,e,rows in records():
    for j in rows:
        _,_,t,edits,cone,r,reset,diff=j['offset']
        pk=list(map(bytes.fromhex,j['requests']))
        rep=list(map(bytes.fromhex,j['responses']))
        read=(t+1)%cad==0
        loads=sum(p[1] for p in pk if p[:1]==b'L')
        cmds=r*(1 if k=='ring' else 2)
        fresh=n*(1 if k=='ring' else 2)*bool(edits)
        req,rx=sum(map(len,pk)),sum(map(len,rep))
        assert req+rx==((42+4*len(j['memory'])) if not t else 0)+(3+17*loads if loads else 0)+15*bool(r)+(3+17*n*n)*read
        wire=(req+rx)*1e7/(115200 if n==2 else 1e9/11.765/109)
        w.writerow([n,k,seed,cad,t,len(e[t]),edits,cone,diff,r,reset,loads,cmds,fresh,n*n*cmds,
            sum(j['spans']),j['outer'],req,rx,len(pk),(4*n*n if k=='flow' else (n*n+7)//8)*read,
            round(wire,5),round(wire+j['outer']*(20 if n==2 else 11.765)/1000,5)])

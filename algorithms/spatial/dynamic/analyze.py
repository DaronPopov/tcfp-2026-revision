from measure import *
from statistics import median
import csv

def sample(f):return csv.reader((R/(f+'.csv')).read_text().splitlines())
def batch(root=R):
    cpu=defaultdict(list);ab=defaultdict(list)
    for i in '123':
        for row in csv.reader((root/f'cpu{i}.csv').read_text().splitlines()):
            cpu[tuple(map(int,row[:6]))].extend(int(v)/16 for v in row[6:])
        for row in csv.reader((root/f'compact{i}.csv').read_text().splitlines()):
            key=tuple(map(int,row[:4]))
            cpu[*key,4,0].append(int(row[-2])/256)
            ab[tuple(map(int,row[:4]))].append(int(row[-1])/int(row[-2]))
    host={tuple(map(int,row[:4])):median(map(int,row[4:]))/25 for row in csv.reader((root/'host.csv').read_text().splitlines())}
    for n,k,seed,cad,e,rows in records():
        key=n,names.index(k),seed,cad
        methods=[p[-2] for p in cpu if p[:4]==key and p[-1]==0]
        win=min(methods,key=lambda m:median(cpu[*key,m,0]))
        a=sorted(cpu[*key,win,0]);cold=sorted(cpu[*key,0 if win==4 else win,1]); warm=median(cpu[*key,0 if win==4 else win,0])
        cut=sorted(ab[key])
        ref=median(a);h=host[key]
        clock=20 if n==2 else 11.765
        baud=115200 if n==2 else 1e9/clock/109
        cmds=busy=issue=tx=req=rep=0
        changes=sites=diff=reloads=0
        for j in rows:
            _,_,t,edits,cone,r,reload,changed=j['offset']
            changes+=edits;sites+=cone;diff+=changed;reloads+=reload
            m=len(j['events']);cmds+=m
            gap=3 if n==2 else 4
            span=sum(20+int(v[0]==0x44a) for v in j['events'])+max(0,m-1)*gap
            assert m==r*len(j['memory']) and span==sum(j['spans']) and j['outer']==span+4*bool(m)
            for idx,(w,start,p,mask,z) in enumerate(j['events']):
                assert z-start==20+int(w==0x44a) and z-p==2 and int(mask,16)==2**(n*n)-1
                if idx:assert start==j['events'][idx-1][-1]+gap
            busy+=j['outer'];issue+=span
            req+=sum(len(v)//2 for v in j['requests'])
            rep+=sum(len(v)//2 for v in j['responses'])
            tx+=len(j['requests'])
        wire=(req+rep)*1e10/baud
        total=wire+busy*clock+h
        yield dict(side=n,job=k,seed=seed,cadence=cad,method=win,p05=a[4],cpu_ns=ref,p95=a[88],
            cold_ns=median(cold),cold_saving=1-warm/median(cold),
            mask_saving=1-median(cut) if cut else '',lower=1-cut[88] if cut else '',
            edits=changes,affected=sites,changed=diff,reloads=reloads,commands=cmds,receipts=cmds*n*n,
            issue=issue,busy=busy,tx=tx,request=req,reply=rep,useful=(4*n*n if k=='flow' else (n*n+7)//8)*16//cad,
            cpu_ticks=ref/clock,host_ns=h,compute_ns=busy*clock,wire_ms=wire/1e6,total_ms=total/1e6,
            events_s=16e9/total,queries_s=16e9/total/cad,plus_guard_ms=total/1e6+tx)

if __name__=='__main__':
    rows=list(batch(Path(sys.argv[1]) if len(sys.argv)>1 else R))
    w=csv.DictWriter(sys.stdout,rows[0].keys(),lineterminator='\n')
    w.writeheader()
    for row in rows:w.writerow({k:round(v,5) if type(v)==float else v for k,v in row.items()})

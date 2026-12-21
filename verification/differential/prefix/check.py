import sys,csv,subprocess,tempfile,collections,gzip
from pathlib import Path
def s(x):return max(-2**31,min(2**31-1,x))
def decode(p):return int.from_bytes(p,'big',signed=True)
def tile(x):return [decode(x[i:i+4]) for i in range(0,16,4)]
def pack(t):return ''.join('%08x'%(v%2**32) for v in t[::-1])
def validate(events,states):
    assert len(events['I'])==len(events['A'])==len(events['D'])==len(events['S'])==len(events['C'])==21
    for k,(i,a,h,c,d) in enumerate(zip(*(events[x] for x in 'IASCD'))):
        j=k%3
        assert i[1:]==[str([2,3,0][j]),str(j)]
        assert int(a[0])==int(i[0])+1 and int(h[0])==int(a[0])+8
        assert int(c[0])==int(h[0])+10+(j==0)
        assert c[1:]==['1ffffffffffff']*2+['3']
        assert int(d[0])==int(c[0])+1
        if k:assert int(i[0])==int(events['D'][k-1][0])+4
        assert d[1:]==states[k],(k,d[1:3],states[k][:2])
def mutants(e,states):
    import copy
    for key,pos,v in [('C',1,'1'),('C',2,'0'),('A',0,'3633'),('D',0,'3651'),('D',1,'0'),('D',2,'bad')]:
        d=copy.deepcopy(e);d[key][0][pos]=v
        try:validate(d,states)
        except AssertionError:print('detected',key,pos,v)
        else:raise RuntimeError
    d=copy.deepcopy(e);d['C'].append(d['C'][0])
    try:validate(d,states)
    except AssertionError:print('detected duplicate commit')
    else:raise RuntimeError
def groups(path):
    e=collections.defaultdict(list)
    for line in open(path):
        if line[:2] not in ['%s '%x for x in 'BPIASCDTLE']:continue
        name,*v=line.split()
        e[name].append(v)
        if name=='E':
            yield e
            e=collections.defaultdict(list)
def run():
    cli=Path(sys.argv[1]);raw=Path(sys.argv[2])
    f=open('fixtures/stim')
    total=exact=positions=0
    with tempfile.TemporaryDirectory() as temp,open('results/lean.in','w') as inp,open('results/words','w') as exp:
      path=Path(temp)/'case.hex'
      for idx,e in enumerate(groups(raw)):
        assert e['B']==[[str(idx)]] and int(next(f).split()[0])==idx
        p=[bytes(map(int,next(f).split()[1:])) for _ in range(5)]
        path.write_text(''.join(q.hex()+'\n' for q in p))
        out=subprocess.check_output([cli,'program',path],text=True).splitlines()
        cpp=[a.split()[2:] for a in out if a.startswith('step')]
        reply=''.join(a.split()[1] for a in out if a.startswith('reply'))
        rows=[tile(p[1][i+1:i+17]) for i in range(2,len(p[1]),17)]
        assert [v[1:] for v in e['L']]==[['%x%x'%(k//7,k%7),pack(t)] for k,t in enumerate(rows)]
        b=[r[3] for r in rows];x=[r[0] for r in rows]
        print(*x,*b,file=inp)
        states=[]
        for j in range(21):
            c=x[-7:]+x[:-7]
            x=[x[:42]+[0]*7,c,[s(v+w) for v,w in zip(x,b)]][j%3]
            states.append([pack([v,rows[i][1],c[i],b[i]]) for i,v in enumerate(x)])
            print(*x,file=exp)
        validate(e,states)
        if idx==0:
            mutants(e,states)
            with open('COMMAND_TRACE.csv','w') as h:
                wr=csv.writer(h);wr.writerow(['id','hex','issue','accepted','step_start','commit_check','done','runner_observes'])
                for k,ev in enumerate(zip(*(e[n] for n in 'IASCD'))):
                    wr.writerow([k+1,['44a','42b','4c8'][k%3],*[v[0] for v in ev],int(ev[-1][0])+1])
        assert cpp==states
        tx=''.join(a[1] for a in e['T'])
        assert tx==reply=='0606060001000406'+''.join(''.join(t[k:k+8] for k in (24,16,8,0)) for t in states[-1])
        safe=True
        for col in range(7):
            accum=math=0;ok=True
            for k in range(col,49,7):
                math+=b[k];accum=s(accum+b[k])
                ok &= math==s(math);safe &= ok;positions+=ok
                assert x[k]==accum and (not ok or x[k]==math)
        exact+=safe;total+=1
    assert total==1052 and not f.read()
    print('cases',total,'exact grids',exact,'safe prefixes',positions,'of',total*49,'tiles',total*49*21,'bytes',total*792)
    with gzip.open('results/events.gz','wb') as z:z.write(raw.read_bytes())
if __name__=='__main__':run()

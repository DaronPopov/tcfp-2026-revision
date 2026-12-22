"""Cross-check XSim accept/emit transcript, P03 oracle and SAIF before estimation."""
from pathlib import Path
import re,sys,hashlib,subprocess,csv
def sha(data):return hashlib.sha256(data).hexdigest()
def check(data,c,p,num,mode):
    assert b'(TIMESCALE  1 ps)' in data and int(re.search(rb'DURATION +(\d+)',data)[1])==p*c
    def get(x):
        a,b,xx,z,tc=map(int,re.search(rb'\('+x+rb' +\(T0 (\d+)\) \(T1 (\d+)\) \(TX (\d+)\) \(TZ (\d+)\) .*?\(TC (\d+)\)',data).groups())
        assert a+b==c*p and xx==z==0
        return b,tc
    assert get(b'clk')==(c*(p//2),2*c)
    assert get(b'rst')==(0,0)
    assert get(b'valid')==(num*p,2*num)
    assert get(b'take')[1]==2*num+{'idle':1,'warm':0,'pace':0}.get(mode,-1)
    assert get(b'response')[1]==2*num
    return len(re.findall(rb'\(T[XZ] [1-9]',data))
def main(root):
    log=(root/'xsim.log').read_text()
    assert '\nPASS\n' in log and 'Fatal' not in log and 'ERROR:' not in log
    if root.name.endswith('timed'):
        assert 'SDF backannotation was successful' in (root/'log').read_text()
    f=open(root/'input')
    events=iter(x.split() for x in log.splitlines() if x.startswith(('PUT ','GOT ','T ','OK ')))
    out=csv.writer(open(root/'index.csv','w'),lineterminator='\n')
    out.writerow('name start_ps cycles period_ps responses xz raw normalized history outputs'.split())
    for line in open(root/'jobs'):
        key,start,c,p,num=line.split()
        c,p,num=map(int,(c,p,num));n=2 if p==20000 else 7
        mode,limit,offs=map(int,next(f).split())
        raw=[];got=[];cycles=0
        for i in range(limit):
            ring,t,s,y,h,r,mask=next(f).split()
            for _ in range(int(h)):next(f)
            put=next(events);answer=next(events);tick=next(events)
            assert put[0]=='PUT' and int(put[1],16)==int(s,16) and put[2:]==[ring,t]
            target=int(y,16)
            interlock=sum(int(all(target>>(col+j*n)&1 for j in range(n)))<<col for col in range(n))
            assert answer[0]=='GOT' and int(answer[1],16)==target and int(answer[2],16)==interlock and int(answer[3])==i
            assert tick[:2]==['T',str(i)]
            if i or mode not in [1,2]:
                cycles+=20 if mode==3 else int(tick[2])+int(tick[-1])+1
                raw.append(put);got.append(answer)
        assert (200 if mode==1 else cycles)==c and len(raw)==num
        ok=next(events)
        assert ok[:3]==['OK',str(mode),str(limit)] and abs(int(ok[3])-int(start)-c*p)<=500
        src=root/(key+'.saif');data=src.read_bytes()
        xz=check(data,c,p,num,key.split('_')[1])
        dst=root/(key+'.mapped')
        subprocess.run([sys.executable,Path(__file__).with_name('names.py'),src,dst],check=True)
        out.writerow([key,start,c,p,num,xz,sha(data),sha(dst.read_bytes()),sha(str(raw).encode()),sha(str(got).encode())])
    assert next(events,None)==None
if __name__=='__main__':main(Path(sys.argv[1]))

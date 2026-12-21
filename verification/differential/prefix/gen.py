import random,json
from pathlib import Path
rng=random.Random(60521)
base=Path('../NER-05/fixtures')
def fixture(name):return [bytes.fromhex(x) for x in (base/name).read_text().splitlines()]
def word(x):return (x%2**32).to_bytes(4,'big')
def packet(b,p,field=None,w=None,ops=None,n=7):
    a=fixture('prefix17.hex')
    if field is None:field=[65536]*42+[0]*7
    a[1]=b'L1'+b''.join(bytes([i//7*16+i%7])+word(p[i])+word(field[i])+word(0)+word(b[i]) for i in range(49))
    if w:a[0]=a[0][:7]+b''.join(bytes([7+i])+word(v) for i,v in enumerate(w))+a[0][27:]
    if ops:
        a[2]=b'P\x00'+bytes([len(ops)])+b''.join(map(word,ops))
        a[3]=a[3][:8]+bytes([len(ops),0,n])
    return a
def emit(f,i,a,reset=2,salt=0,delay=0):
    print(i,reset,salt,delay,file=f)
    for p in a:print(len(p),*p,file=f)
if __name__=='__main__':
 with open('fixtures/stim','w') as f:
    for i,x in enumerate([17,-77]):
        a=fixture('prefix%d.hex'%x)
        assert a==packet(list(range(-24,25)),[x]*49)
        emit(f,i,a)
    for j in range(-1,49):emit(f,j+3,packet([int(k==j) for k in range(49)],[0]*49))
    M=2**31
    for j in range(1000):
        def rand():return rng.randrange(-M,M)
        b=[rand() for _ in range(49)]
        if j%5==1:b=[rng.randint(-M//8,M//8) for _ in b]
        if j%5==2:b=rng.choices([-M,M-1,1,-1,0],k=49)
        if j%5==3:b=rng.choices([M//7,M//7+1,-(M//7),-M//7],k=49)
        if j%5==4:
            for k in range(j%7,49,7):b[k]=previous[k]
        previous=b
        p=[rand() for _ in b]
        emit(f,j+52,packet(b,p),*( [rng.randrange(2,6),rng.randrange(1,500),rng.randrange(3)] if j>=800 else []))

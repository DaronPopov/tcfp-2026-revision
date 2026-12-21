import random
from pathlib import Path
r=random.Random(4906)
def sat(x): return min(max(x,-2**31),2**31-1)
def oracle(full,words):
    xs=[v if full else (v>>12)<<12 for v in words]
    a=0
    for k in range(4):
        a=sat(a+sat(xs[k]*xs[k+4]>>16))
    return a
due=None
cancel=count=held=0
with open('inputs','w') as f,open('expected','w') as g:
    for t in range(24000):
        start,mode=r.randrange(2),r.randrange(2)
        reset=t%24==0 or r.randrange(20)==0
        x=[r.randrange(-2**21,2**21) for _ in range(8)]
        print(t,int(reset),start,mode,*x,file=f)
        done=0
        if reset:
            cancel+=due is not None
            due=None
            out=0
        elif due is not None:
            held+=start
            if t==due:
                due=None
                out=value
                done=1
                count+=1
        elif start:
            due=t+6
            value=oracle(mode,x)
        print(t,out,done,file=g)
assert cancel and count
print('1000 traces 24000 edges',count,'completions',cancel,'aborts',held,'ignored starts')

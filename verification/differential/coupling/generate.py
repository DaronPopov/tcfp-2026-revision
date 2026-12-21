import random
r=random.Random(4905)
lo,hi=-2**31,2**31-1
def sat(v): return min(hi,max(lo,v))
def mac(m,x):
    q=lambda v:v if m else v-v%4096
    y=0
    for p,w in zip(x,x[4:]):
        y=sat(y+sat(q(p)*q(w)//65536))
    return y
i=out=mut=0
def tick(reset,start,m,x,done=0):
    global i
    print(i,reset,start,m,*x,file=inputs)
    print(i,out,done,file=expected)
    i+=1
inputs=open('inputs','w')
expected=open('expected','w')
ops=open('ops','w')
ret=open('ret','w')
edge=[0,1,-1,65536,-65536,hi,lo,4095,-4097,32768,hi,-1,lo,1,4096,0]
tick(1,1,1,edge[:8])
for j in range(16016):
    m=j%2
    x=(edge*2)[j:j+8] if j<16 else [r.randint(lo,hi) for _ in range(8)]
    if j>=12016: x=[v//16384 for v in x]
    print(m,*x,file=ops)
    y=mac(m,x)
    mut+=y!=mac(1-m,x)
    tick(0,1,m,x)
    for k in range(1,7):
        if k==6: out=y
        tick(0,k%2 if j%3 else 1,1-m,x[::-1],int(k==6))
    print(y,file=ret)
    if j%10==0: tick(0,0,m,x)
tick(0,1,1,x)
out=0
tick(1,1,0,x)
for _ in range(7): tick(0,0,0,x)
assert mut>0
print('edges',i,'precision mutation differences',mut)

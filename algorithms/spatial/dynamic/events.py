"""A08 v1 synthetic generator. Records are absolute replacements, not deltas."""
from random import Random
import json

def stream(n,kind,seed):
    rng=Random(seed+n)
    m=n*n
    H=2147483647
    def cell(i,k):
        return [i,k,int(kind=='ring' or (sum(divmod(i,n))%n!=n-1))]
    end=n-1
    signed=kind=='flow'
    hot=lambda: rng.choice([-2147483648,-1,1,H]) if signed else H
    edits=[[],[cell(0,H)],[cell(1,H)],[cell(0,0)],[cell(1,0)],
           [cell(end,hot())],[cell(end,0)],[]]
    edits+=[[cell(i,hot()) for i in (0,1,n,n+1)],
            [[0,H,int(kind=='ring')]], [cell(0,H)],
            [cell(i,hot() if signed or i%2 else 0) for i in range(m)],
            [cell(i,0) for i in range(m)]]
    for size in [1,n,2]:
        edits.append([cell(i,hot()) for i in rng.sample(range(m),size)])
    return edits

def cases():
    for n in (2,7):
        for k in ('reach','ring','flow'):
            for seed in (808,828):
                yield n,k,seed,stream(n,k,seed)

if __name__=='__main__':
    for row in cases():print(json.dumps(row,separators=(',',':')))

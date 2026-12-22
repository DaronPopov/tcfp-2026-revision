"""Bounded screen, kept separate from command simulation. No candidate pruning."""
from itertools import product
from json import dumps
from model import MASK,COPY,INC,DIRECT,SWAP

def search():
    # Two north-linked sites, field (one,zero), coupling refreshed before every op.
    alphabet=[MASK,COPY,INC,DIRECT,SWAP]
    cases=list(product((-2,0,3),repeat=4))
    tested=[]
    for length in (1,2):
        for body in product(alphabet,repeat=length):
            fail=None
            for j,(a,b,x,y) in enumerate(cases):
                p,q=x,y
                for word in body*2:
                    if word==MASK:
                        q=0
                    elif word==COPY:
                        p,q=q,p
                    elif word==INC:
                        p,q=p+a,q+b
                    else:
                        p,q=q+a,p+b
                if (p,q)!=(a,a+b):
                    fail=[j,p,q]
                    break
            tested.append(dict(body=body,first_failure=fail))
    winners=[r['body'] for r in tested if r['first_failure'] is None]
    return dict(domain=[-2,0,3],size=len(cases),tested=tested,winners=winners,selected=winners[0])

if __name__=='__main__':
    print(dumps(search(),indent=2))

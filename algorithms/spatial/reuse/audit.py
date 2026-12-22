"""Domain, invariant, bounded search and independent scalar incremental controls."""
import itertools,json
from dataclasses import replace
from planner import config,Cache,validate,plan,PAIR,Program,graph,sat,HI,LO,U
from cases import stream,KINDS
from qualify import expected
from model import step,decode

def incremental(n,old,b,y):
    # Serial suffix repair on ordinary unsegmented columns. Stop at last edit
    # if the outgoing phase there has converged to the old answer.
    z=y.copy()
    for j in range(n):
        rows=[r for r in range(n) if old[j+n*r]!=b[j+n*r]]
        if rows:
            for r in range(rows[0],n):
                i=j+n*r
                z[i]=max(LO,min(HI,b[i]+(z[i-n] if r else 0)))
                if r>=rows[-1] and z[i]==y[i]:
                    break
    return z

def delta(n,old,new,y):
    """Certificate by exact prefix inspection. Diagnostic only, never sent."""
    out=[0]*len(y)
    for j in range(n):
        a=b=0
        for i in range(j,n*n,n):
            a+=old[i]
            b+=new[i]
            if not all(LO<=x<=HI for x in (a,b,b-a,new[i]-old[i])):
                return None
            out[i]=sat(y[i]+(b-a))
    return out

def execute(c,p):
    x=p.start
    for w in PAIR*p.rounds:
        x=step(x,c.n,c.weights,w)
    return x

def bounded():
    for k in KINDS:
        c=config(2,k)
        inputs=list(map(list,itertools.product((0,HI),repeat=4)))
        ys=[expected(c,b) for b in inputs]
        tests=0
        for a,y in zip(inputs,ys):
            cache=Cache(c,1,tuple(y))
            for b,z in zip(inputs,ys):
                for policy in ('plain','seed'):
                    p=plan(c,1,a,b,cache,policy)
                    assert execute(c,p)==z
                    assert validate(c,z,b)
                    tests+=1
        yield k,tests

def witnesses():
    # Ground the bound with every single position on both grids.
    for n in (2,7):
        for k in ('prefix','split','cone'):
            c=config(n,k)
            a=[0]*(n*n)
            cache=Cache(c,0,tuple(expected(c,a)))
            for i in range(n*n):
                b=a.copy()
                b[i]=1
                z=expected(c,b)
                for policy in ('plain','seed'):
                    p=plan(c,0,a,b,cache,policy)
                    # Bounded enumeration over 0..L pairs for a concrete witness.
                    x=p.start
                    matches=[]
                    for t in range(max(graph(c)[0])+2):
                        if x==z:
                            matches.append(t)
                        for word in PAIR:
                            x=step(x,n,c.weights,word)
                    assert matches[0]==p.rounds
                    yield [n,k,i,policy,matches[0]]

def faults():
    c=config(7,'prefix')
    old=[0]*49
    y=expected(c,old)
    cache=Cache(c,4,tuple(y))
    b=old.copy()
    b[42]=7
    faults={}
    for label,index,col in [('phase',0,0),('field',42,1),('carry',42,2),('bias',42,3)]:
        corrupt=[list(t) for t in y]
        corrupt[index][col]+=1
        bad=replace(cache,grid=tuple(map(tuple,corrupt)))
        p=plan(c,4,old,b,bad)
        assert p.reason=='fallback' and execute(c,p)==expected(c,b)
        faults[label]=p.reason
    for label,bad in [('version',replace(cache,version=3)),
                      ('profile',replace(cache,cfg=config(2,'prefix'))),
                      ('mask',replace(cache,cfg=config(7,'split'))),
                      ('weights',replace(cache,cfg=config(7,'cone'))),
                      ('image',replace(cache,cfg=replace(c,image='stale')))]:
        p=plan(c,4,old,b,bad)
        assert p.reason=='fallback' and execute(c,p)==expected(c,b)
        faults[label]=p.reason
    for label,target,values in [('overflow',c,[HI+1]*49),
                                 ('boolean',config(7,'reach'),[1]*49),
                                 ('unknown taps',replace(c,weights=(0,U,0,0)),b)]:
        try:
            plan(target,4,old,values,cache)
        except ValueError:
            faults[label]='reject'
        else:
            raise AssertionError(label)
    # Phase correct but stale terminal C gives 8 rather than 7 if trusted.
    assert sat(1+b[42])==8 and expected(c,b)[42][0]==7
    for s in (1,-1):
        x=HI if s>0 else LO
        a=[0]*49
        a[0],a[7],a[14]=x,s,-s
        b=a.copy()
        b[7]=0
        before=expected(c,a)[14][0]
        after=expected(c,b)[14][0]
        assert before==after and sat(before-s)!=after
        faults['unsafe'+str(s)]=[before,after,sat(before-s)]
    assert HI-LO==4294967295
    faults['delta_overflow']=HI-LO
    faults['half_floor']=[-1//2,1//2,(-1+1)//2]
    # A wrong cut leaks row two into the second segment.
    c=config(7,'split')
    b=[0]*49
    b[14]=1
    x=expected(c,b)
    x[14]=(1,U,0,1)
    for w in PAIR:
        x=step(x,7,c.weights,w)
    assert x[21][0]==1 and expected(c,b)[21][0]==0
    faults['missing_cut']=[21,0,1]
    return faults

if __name__=='__main__':
    assert tuple(map(decode,PAIR))==((2,0,1,1),(0,2,3,1))
    print(json.dumps(dict(endpoint_checks=dict(bounded()),faults=faults(),
                          first_match=list(witnesses())),separators=(',',':')))

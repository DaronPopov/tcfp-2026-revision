"""Finite graph translation for unit-tap phased recurrence. No hardware model."""
from planner import config,depths,graph
import subprocess,json,hashlib

def solve(n,k,j):
    c=config(n,k)
    rank,edges=graph(c)
    horizon=max(depths(c,{j}))
    buf=['(set-logic QF_BV)','(set-option :timeout 15000)',
         '(define-fun plus ((a (_ BitVec 32)) (b (_ BitVec 32))) (_ BitVec 32) '
         '(let ((s (bvadd ((_ sign_extend 1) a) ((_ sign_extend 1) b)))) '
         '(ite (bvsgt s (_ bv2147483647 33)) #x7fffffff '
         '(ite (bvslt s ((_ sign_extend 1) #x80000000)) #x80000000 ((_ extract 31 0) s)))))']
    def define(name,expr):
        buf.append(f'(define-fun {name} () (_ BitVec 32) {expr})')
        return name
    idx=range(n*n)
    for i in range(n*n+1):
        buf.append(f'(declare-const b{i} (_ BitVec 32))')
    old=[f'b{i}' for i in idx]
    new=old.copy()
    new[j]=f'b{n*n}'
    def agg(x,i):
        a,b=([x[p] for p in edges[i]]+['#x00000000']*2)[:2]
        return f'(plus {a} {b})'
    def oracle(v,tag):
        x=[None]*len(v)
        for i in sorted(idx,key=rank.__getitem__):
            x[i]=define(f'{tag}{i}',f'(plus {agg(x,i)} {v[i]})')
        return x
    x=oracle(old,'x')
    spec=oracle(new,'o')
    witness=[]
    for t in range(horizon+1):
        if t>=horizon-1:
            diffs=[f'(distinct {x[i]} {spec[i]})' for i in idx]
            if t==horizon:
                diffs.extend(f'(distinct {carry[i]} {agg(spec,i)})' for i in idx)
            buf.append('(push 1)')
            if t<horizon:
                buf.extend(f'(assert (= b{i} #x00000000))' for i in idx)
                buf.append(f'(assert (= b{n*n} #x00000001))')
            buf+=['(assert (or '+' '.join(diffs)+'))','(check-sat)','(pop 1)']
        if t<horizon:
            carry=[define(f'c{t}_{i}',agg(x,i)) for i in idx]
            x=[define(f'p{t}_{i}',f'(plus {carry[i]} {new[i]})') for i in idx]
    data='\n'.join(buf)
    result=subprocess.run(['z3','-in'],input=data,text=True,check=True,capture_output=True,timeout=40)
    assert result.stdout.split()==['sat','unsat'],result.stdout
    return dict(side=n,kind=k,edit=j,H=horizon,one_short='sat',final='unsat',
                script=hashlib.sha256(data.encode()).hexdigest())

if __name__=='__main__':
    for n in (2,7):
        for k in ('prefix','split','cone'):
            for j in range(0,n*n,n):
                print(json.dumps(solve(n,k,j)))

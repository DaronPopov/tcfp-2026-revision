"""Structural support through both commands plus two-run SMT on 32-bit phases."""
from portfolio import layout, job, phases
from model import neighbors,U
import subprocess,json

def support(n,kind):
    rank,field,w=layout(n,kind)
    size=n*n
    # Named supports, conditional on fixed weights and mask values.
    x=[{i} for i in range(size)]
    history=[]
    links=[[j for j,t in zip(neighbors(n,i),w) if t and field[j]] for i in range(size)]
    assert all(rank[j]<rank[i] for i,L in enumerate(links) for j in L)
    for _ in range(max(rank)+1):
        masked=[v if f else set() for v,f in zip(x,field)]
        x=[{size+i}.union(*(masked[j] for j in L)) for i,L in enumerate(links)]
        history.append(sum(any(j<size for j in s) for s in x))
    assert history[-1]==0 and all(i+size in s for i,s in enumerate(x))
    return dict(rank=rank,parents=links,live_outputs=history,
                bias_support=[sorted(j-size for j in s) for s in x])

def smt(n,kind):
    graph=support(n,kind)
    m=n*n
    depth=max(graph['rank'])+1
    # Full bit-vector adds, no unbounded integer abstraction.
    lines=['(set-logic QF_BV)','(set-option :timeout 15000)',
           '(define-fun plus ((a (_ BitVec 32)) (b (_ BitVec 32))) (_ BitVec 32) '
           '(let ((s (bvadd ((_ sign_extend 1) a) ((_ sign_extend 1) b)))) '
           '(ite (bvsgt s (_ bv2147483647 33)) #x7fffffff '
           '(ite (bvslt s ((_ sign_extend 1) #x80000000)) #x80000000 ((_ extract 31 0) s)))))']
    for prefix in ('b','x0_','y0_'):
        lines.extend(f'(declare-const {prefix}{i} (_ BitVec 32))' for i in range(m))
    for k in range(1,depth+1):
        for p in 'xy':
            for i,L in enumerate(graph['parents']):
                args=[f'{p}{k-1}_{j}' for j in L]+['#x00000000']*(2-len(L))
                lines.append(f'(define-fun {p}{k}_{i} () (_ BitVec 32) (plus (plus {args[0]} {args[1]}) b{i}))')
    # Early witness is concrete to keep the SAT side small. Final test is unrestricted.
    lines+=['(push 1)']
    for i,r in enumerate(graph['rank']):
        for var,v in [(f'b{i}',0),(f'x0_{i}',int(r==0)),(f'y0_{i}',0)]:
            lines.append(f'(assert (= {var} (_ bv{v} 32)))')
    for k in (depth-1,depth):
        diffs=' '.join(f'(distinct x{k}_{i} y{k}_{i})' for i in range(m))
        lines.extend([f'(assert (or {diffs}))','(check-sat)'])
        if k<depth:
            lines.append('(pop 1)')
    out=subprocess.run(['z3','-in'],input='\n'.join(lines),text=True,capture_output=True,check=True,timeout=40)
    assert out.stdout.split()==['sat','unsat'],out.stdout
    return out.stdout.split()

if __name__=='__main__':
    results={}
    for n in [2,7]:
        for k in ['split','prefix','cone','signed']:
            r=support(n,k)
            if k!='signed':
                r['short_full']=smt(n,k)
            results[f'{k}{n}']=r
    print(json.dumps(results,separators=(',',':')))

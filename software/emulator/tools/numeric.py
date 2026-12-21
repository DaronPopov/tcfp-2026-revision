"""Independent Python integer checks including exact scaled products."""
import sys,statistics,csv,math
from pathlib import Path
w=Path(sys.argv[1]);d=Path(sys.argv[2]);U=65536;L=-2**31;H=2**31-1
def signed(q):return (q-L)%2**32+L
def sat(q):return max(L,min(q,H))
out=csv.writer(sys.stdout);out.writerow(['source','kind','n','mean','mae','p95','max','clipped_products','zeroed_nonzero'])
def emit(label,kind,err,clips=0,zero=0):
 a=sorted(map(abs,err));out.writerow([label,kind,len(a),statistics.mean(err),statistics.mean(a),a[math.ceil(.95*len(a))-1],a[-1],clips,zero])
for label,src,n in [('NER02',w/'arith',60324),('new',d/'extras.out',100000)]:
 pairs=set();errors=[[],[]];clipped=[0,0];zeros=[0,0]
 with src.open() as f:
  for i in range(n):
   a,b,*y=[signed(int(z,16)) for z in next(f).split()]
   assert (a,b) not in pairs;pairs.add((a,b))
   product=a*b;floor=product//U;approx=(a//4096)*(b//4096)*256
   quotient=(L if a<0 else H) if not b else sat(abs(a)*U//abs(b)*(-1 if product<0 else 1))
   assert y==[sat(a+b),signed(a+b),sat(a-b),sat(floor),signed(floor),sat(approx),quotient,49 if b else 0]
   for j,v in enumerate([floor,approx]):
    err=sat(v)*U-max(L*U,min(H*U,product))
    assert abs(err)<=((abs(a)+abs(b))*4096+4096**2 if j else U)
    assert sat(v)*product>=0
    errors[j].append(err/(U*U));clipped[j]+=v!=sat(v);zeros[j]+=int(v==0 and product!=0)
 for k,name in enumerate(['full','narrow']):emit(label,name,errors[k],clipped[k],zeros[k])
s={};t={}
for row in (w/'lut').read_text().splitlines():
 p,x,y,z=[signed(int(q,16)) for q in row.split()];s[p]=y;t[x]=z
assert len(s)==256 and len(t)==10389 and [t[x] for x in sorted(t)]==sorted(t.values())
assert all(s[i]==-s[(i+128)%256] for i in s)
assert all(t[x]==-t[-x] for x in t if -x in t) and t[L]==-U and t[H]==U
emit('NER02','sine',[v/U-math.sin(math.tau*k/256) for k,v in s.items()])
emit('NER02','tanh',[v/U-math.tanh(k/U) for k,v in t.items()])

"""Sample errors in represented units. Compare actual RTL only after exact checks."""
from pathlib import Path
import sys,csv,math,statistics
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'oracle'))
from model import wrap,H,L,U
w=Path(sys.argv[1])
out=csv.writer(sys.stdout)
out.writerow(['group','samples','mean_error','mean_absolute','p95_absolute','max_absolute','max_bound_excess'])
groups={}
def append(name,value,bound):
 assert abs(value)<=bound+1e-12
 groups.setdefault(name,[]).append((value,bound))
pairs=set()
for row in (w/'arith').read_text().splitlines():
 a,b,_,_,_,full,_,nar,_,_=map(lambda v:wrap(int(v,16)),row.split())
 assert (a,b) not in pairs
 pairs.add((a,b))
 ref=min(H,max(L,(a*b)/U))/U
 append('full vs clipped ideal',full/U-ref,1/U)
 bound=(abs(a)+abs(b))/(16*U)+1/256+1/U
 append('narrow vs clipped ideal',nar/U-ref,bound)
 append('narrow vs full', (nar-full)/U,bound)
 if 0<=a<=8*U and 0<=b<=2*U:append('original positive domain',nar/U-ref,bound)
 if a*b<0:append('opposite signs',nar/U-ref,bound)
 if a*b>0 and a<0:append('both negative',nar/U-ref,bound)
 assert a*b*nar>=0
phases={}
table={}
for row in (w/'lut').read_text().splitlines():
 p,x,y,z=[wrap(int(v,16)) for v in row.split()]
 phases[p]=y
 table[x]=z
 assert x*z>=0
 append('tanh vs ideal',z/U-math.tanh(x/U),.03125+.5/U)
assert len(phases)==256 and len(table)==10389
values=[table[x] for x in sorted(table)]
assert values==sorted(values)
for x,y in table.items():
 if -x in table:assert table[-x]==-y
for p,y in phases.items():
 assert phases[(p+128)%256]==-y
 append('sine vs ideal',y/U-math.sin(math.tau*p/256),.37)
for name,items in groups.items():
 errors=[e for e,_ in items]
 absolute=sorted(map(abs,errors))
 out.writerow([name,len(items),statistics.mean(errors),statistics.mean(absolute),
               absolute[math.ceil(.95*len(items))-1],absolute[-1],max(abs(e)-b for e,b in items)])

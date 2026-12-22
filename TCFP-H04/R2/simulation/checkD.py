import sys,io
sys.path.insert(0,'physical')
import d1
r=d1.r
def test(status,epoch,v):
 sent=[]
 q=[bytes.fromhex('04010000'),status,epoch,v,status]
 r.select.select=lambda f,*args: (f if len(sent)>5-len(q) else [],[],[])
 r.os.write=lambda fd,a: sent.append(a) or len(a)
 r.os.read=lambda fd,n:q.pop(0)
 r.out=io.StringIO()
 d1.inspect(1)
 assert sent==[b'R\x1d',b'v',b'e',b'V',b'v'] and not q
for s,e,v in [('d12e2737',1,'48340401'),('d1082737',0,'48340400')]:
 test(bytes.fromhex(s),e.to_bytes(4,'big'),bytes.fromhex(v))
for s in ('','d1','aa082737','d12e2737'):
 try:test(bytes.fromhex(s),bytes(4),bytes.fromhex('48340400'))
 except RuntimeError:continue
 raise AssertionError(s)
print('PASS two diagnostic traces and four controls')

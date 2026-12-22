from pathlib import Path
import hashlib
def payload(p):
 b=Path(p).read_bytes()
 a=b.index(bytes.fromhex('aa995566'))
 print(p,len(b),a,hashlib.sha256(b[a:]).hexdigest())
 return b
x=payload(Path.home()/'TCFP-H04/R2/profiles/H04-R2/bitstreams/H04-R2.bit')
y=payload('profiles/H05-R/bitstreams/H05-R.bit')
print('first differences',[(i,a,b) for i,(a,b) in enumerate(zip(x,y)) if a!=b][:20])
print('from sync identical',x[x.index(bytes.fromhex('aa995566')):]==y[y.index(bytes.fromhex('aa995566')):])

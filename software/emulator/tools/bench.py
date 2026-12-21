from mapping import *
import subprocess as sp,sys
c=next(c for c in manifest['cases'] if c['id']=='W01-064')
x,b=field(c)
assert not x.any()
data=' '.join(format(t,'.17g') for t in b)
sp.run([sys.argv[1]],input=data,text=True,timeout=120,check=True)

"""Compile a supported torus map to ordinary command packets. No solve here."""
from pathlib import Path
import json,numpy as np
R=Path(__file__).resolve().parents[1]/'emulator/research'
manifest=json.loads((R/'workload-manifest.json').read_text())
U=65536
manifest['cases']+=json.loads((R.parents[1]/'research/stress.json').read_text())
rejections={'box':'no arbitrary clamp','dense':'nonlocal edges','heterogeneous':'shared coefficients','Dirichlet':'periodic boundary','long-range':'one hop stencil only','reduction':'no numerical global reduction','incompatible':'singular incompatible RHS'}
def field(c):
 rng=np.random.default_rng(c['seed'])
 r,s=np.indices((7,7))
 v={'impulse':(r+s==0)*1.,'smooth':np.cos(2*np.pi*r/7)*.6+np.sin(2*np.pi*s/7)*.4,'signed':rng.uniform(-1,1,(7,7))}[c['pattern']].flatten()*c['scale']
 x=np.zeros(49) if c['init']=='zero' else rng.uniform(-.25,.25,49)*c['scale']
 if c['work'] in ['W03','W04']:
  x=v if c['work']=='W03' else (x if c['init']=='signed' else v)
  v=np.zeros(49)
 if c['group'] in ['singular','damped']:v-=v.mean()
 if c['group']=='incompatible':v+=c['scale']
 return x,v
def quant(v):
 return np.clip(np.rint(np.array(v)*U),-2**31,2**31-1).astype(np.int64)
def word(x):return (int(x)%2**32).to_bytes(4,'big')
def half(x):return int(x).to_bytes(2,'big')
def compile_case(c):
 if c['group'] in rejections:raise ValueError(rejections[c['group']])
 lam,h,v,eta=c['coeff']
 if (not np.isfinite(c['coeff']).all() or c['work'] not in ('W01','W02','W03','W04','W06')):raise ValueError('unsupported')
 nonlinear=c['work']=='W04'
 a=0 if nonlinear else 1-eta*(lam+2*(h+v))
 w=np.array([v,v,h,h])*eta
 if abs(a)>=32768 or max(abs(w))>=32768:raise ValueError('coefficient range')
 ops=[0x42b] if nonlinear else [0x401] if a==0 and not c.get("force_mul") else [0x442]
 x,b=field(c)
 init=np.array([x,np.full(49,a),np.zeros(49),eta*b]).T
 raw=quant(init);weights=quant(w)
 regs=[(29,0x04010003),*zip(range(7,11),weights),(11,0),(13,512 if nonlinear else 0)]
 addr=bytes(i//7*16+i%7 for i in range(49))
 packets=[b'B'+bytes([len(regs)])+b''.join(bytes([i])+word(k) for i,k in regs),
 b'L1'+b''.join(bytes([i])+b''.join(map(word,t)) for i,t in zip(addr,raw)),
 b'P'+half(len(ops))+b''.join(map(word,ops)),
 b'Y\x01\x00'+half(1)+half(0)+half(len(ops))+half(manifest['cap']),
 b'Q1'+addr]
 return dict(mode='NATIVE' if len(ops)==1 else 'COMPOSED',a=a,w=w,weights=weights,ops=ops,raw=raw,packets=packets,
             clips=int(np.sum((init*U>2**31-1)|(init*U< -2**31))),x=x,b=b)
def export(c,path):
 p=compile_case(c)
 path.write_text(''.join(k.hex()+'\n' for k in p['packets']))
 return p
if __name__=='__main__':
 import sys
 c=next((c for c in manifest['cases'] if c['id']==sys.argv[1]),None)
 if not c:sys.exit(2)
 try:print(export(c,Path(sys.argv[2]))['mode'])
 except ValueError as e:print('UNSUPPORTED',e);sys.exit(2)

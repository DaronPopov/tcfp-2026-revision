"""Emit a closed live-only profile. All descriptor data verified before packing."""
from pathlib import Path
import sys, hashlib, json
import oracle
from graph import make, save, digest, offsets
src=Path('hardware/g01')
old=Path('hardware/p03')
def bound(n,shape,track):
    out=oracle.adj(n,shape,track,1)
    return 1+max(max(oracle.search(out,[u]).values()) for u in range(n*n))
def pack(g,cap):
    n=g['side'];m=n*n;d=len(g['ports']);iw=(m-1).bit_length()
    assert 2<=n<=8 and max(n,cap)+2<=3*(n+1)<252 and 1<=d<=8
    table={};masks=[0,0];send=[0,0]
    for u,p,v,wrap,*active in g['arcs']:
        k=v*d+p
        assert 0<=u<m and 0<=v<m and 0<=p<d and k not in table
        table[k]=u
        for j,b in enumerate(active):
            masks[j]|=b<<k
            send[j]|=b<<u
    assert len(table)==m*d
    source=sum(u<<(i*iw) for i,u in table.items())
    for i,u in table.items():assert (source>>(i*iw))%(1<<iw)==u
    lines=[f'// {g["id"]} {digest(g)}',f'localparam integer D={d},IW={iw},CYCLIC_CAP={cap};',
           f'if(N!={n})begin:bad_size g01_invalid_profile mismatch();end']
    def const(key,w,b):
        lines.append(f"localparam [{w-1}:0] {key}={w}'h{b:x};")
    const('SOURCE',m*d*iw,source)
    for j,k in enumerate('RC'):
        const(k+'_MASK',m*d,masks[j]);const(k+'_SEND',m,send[j])
    return '\n'.join(lines)+'\n'
def live(n):
    s=(old/'live.sv').read_text().replace('p03_live','g01_live').replace('integer N=2',f'integer N={n}')
    s=s[:s.index('`ifdef OLD1')]+''' g01_core #(.N(N)) engine(
   clk,release_q,launch,start,cyclic,tag,delta,frame,
   done,err,conf,id,alarm,p,w,f,m,elapsed,clear);
'''+s[s.index(' always @(posedge clk)'):]
    return ''.join(l for l in s.replace('clear,available','clear').replace('m,gates,alarm','m,alarm').splitlines(True)
                   if not any(x in l for x in ('assign gates','assign words','assign alarm','words,x')))
def bench(n):
    s=(old/'live_test.sv').read_text().replace('p03_live','g01_live').replace('parameter N=2;',f'parameter N={n};')
    s=s.replace('ep,ew,old','ep,ew,en,old').replace('notify)*(ring?1:2)','notify)')
    s=s.replace('$countones(notify)!=g','notify!==en').replace('%h %h %d",ep,ew,g','%h %h %h",ep,ew,en')
    s=s.replace('`ifndef FIX','').replace('`endif\n     end\n`ifdef FIX','     end\n`ifdef FIX')
    return s[:s.index('`ifdef FIX')]+'     if(i!=h)$fatal(1,"lost");\n'+s[s.index("     want="):]
def generate(out,n,shape,track):
    out.mkdir()
    g=make(n,shape,track)
    oracle.check(g,n,shape,track)
    h=save(g,out/'graph.json')
    (out/'ports.svh').write_text(pack(g,bound(n,shape,track)))
    (out/'live.sv').write_text(live(n))
    (out/'test.sv').write_text(bench(n))
    (out/'core.sv').write_bytes((src/'core.sv').read_bytes())
    with open(out/'source.sha256','w') as f:
        for k in ['graph.json','ports.svh','live.sv','test.sv','core.sv']:
            print(hashlib.sha256((out/k).read_bytes()).hexdigest(),k,sep='  ',file=f)
    return g,h
if __name__=='__main__':
    generate(Path(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4])

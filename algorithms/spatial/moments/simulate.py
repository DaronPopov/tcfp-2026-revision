"""Derived from A04 replay. A second L resets all lanes in the fresh control."""
from moments import *
from check import unpack,sha
import json,subprocess

def jobs_for_test(n):
    x=next(inputs())[1]
    for route in routes:
        frames=[]
        for j in jobs(n,x,route):
            states=list(trace(j))
            rep=replies(j,states)
            frames.append((j['packets'],rep))
            yield j,states,rep
        assert merge(n,x,route,frames)==oracle(x)

def run(n,d):
    name='H05-C' if n==2 else 'A200T-P1'
    files=[]
    for path,h in json.loads(Path('hardware/profiles',name+'.json').read_text())['ordered_inputs']:
        assert sha(Path(path).read_bytes())==h
        if path.endswith('.v'): files.append(path)
    bench=Path('algorithms/spatial/reuse/stream.sv').read_text()
    probes=""" reg was_busy=0;
 always @(negedge clk) if(!dut.rst) begin
   if(dut.u_cmd.prog_busy!=was_busy)
      $display("E %0d %0d",$time,dut.u_cmd.prog_busy);
   was_busy=dut.u_cmd.prog_busy;
 end
"""
    (d/'watch.sv').write_text(bench.replace('endmodule',probes+'endmodule'))
    subprocess.run(['iverilog','-g2012','-s','stream','-o',d/'sim',
                    *(['-DSMALL','-DH01_SIM'] if n==2 else []),*files,d/'watch.sv'],check=True,timeout=90)
    tests=list(jobs_for_test(n))
    cpp=[]
    with (d/'stim').open('w') as f:
        for ix,(j,states,replies) in enumerate(tests):
            print(ix,len(replies),file=f)
            for p,r in zip(j['packets'],replies,strict=True):
                print(len(p),len(r),*p,file=f)
            w=j['words']
            k=j['seam']
            for part in ([w[:k],w[k:]] if j['route']=='fresh' else [w]):
                args=[n,6,0,1,len(part),*j['weights'],*(v for t in j['grid'] for v in t),*part]
                cpp.append(' '.join(map(str,args)))
    oracle=iter(subprocess.check_output([d/'oracle'],input='\n'.join(cpp)+'\n',text=True).splitlines())
    log=d/f'events{n}'
    with log.open('x') as f:
        subprocess.run(['vvp','sim'],cwd=d,stdout=f,timeout=650,check=True)
    s=log.read_text()
    assert 'COMPLETE' in s
    for ix,(block,(j,states,replies)) in enumerate(zip(('\n'+s).split('\nB ')[1:],tests,strict=True)):
        lines=[t.split() for t in block.splitlines()]
        assert lines.pop(0)==[str(ix)]
        actual=bytes.fromhex(''.join(t[1] for t in lines if t[0]=='T'))
        assert actual==b''.join(replies),(ix,len(actual),actual[:12],replies[0][:12])
        loads=[(int(t[1],16),unpack(t[2])) for t in lines if t[0]=='L']
        assert loads==[(16*(i//n)+i%n,raw([t])) for i,t in enumerate(j['grid'])]*(2 if j['route']=='fresh' else 1)
        ev=iter(t for t in lines if t[0] in ('I','S','P','D'))
        edges=[(int(t[1])//10,int(t[2])) for t in lines if t[0]=='E']
        assert [v for _,v in edges]==[1,0]*(len(edges)//2)
        events=[]
        g=j['grid']
        for w,h in zip(j['words'],states,strict=True):
            if j['route']=='fresh' and len(events)==j['seam']: g=j['grid']
            a,t,word,*x=next(ev)
            t=int(t)
            assert a=='I' and int(word,16)==w and b''.join(map(unpack,x))==raw(g)
            if not events: first=t
            assert next(ev)==['S',str(t+9)]
            a,u,mask=next(ev)
            assert a=='P' and int(mask,16)==(1<<(n*n))-1
            a,z,*x=next(ev)
            clocks,*vals=map(int,next(oracle).split())
            assert a=='D' and int(z)-t==clocks and int(u)==int(z)-2
            assert raw(h)==b''.join(map(unpack,x))==pack('>'+str(len(vals))+'i',*vals)
            events.append([w,t-first,int(u)-first,mask,int(z)-first,sha(raw(g)),sha(raw(h))])
            g=h
        assert next(ev,None) is None
        assert len(edges)==2*(1 if j['route']=='joint' else 2)
        # Exclude host gaps between Y transactions. Include internal descriptor transitions.
        split=j['route'] in ('fresh','staged')
        groups=[events[:j['seam']],events[j['seam']:]] if split else [events]
        spans=[group[-1][4]-group[0][1] for group in groups]
        outer=edges[-1][0]-edges[0][0]-(edges[-2][0]-edges[-3][0] if split else 0)
        assert outer>=sum(spans)
        rec={k:j[k] for k in ('n','kind','route','cold','seam','memory','weights')}
        rec.update(index=ix,offset=j['offset'],requests=[p.hex() for p in j['packets']],responses=[r.hex() for r in replies],
                   events=events,spans=spans,outer=outer)
        print(json.dumps(rec,separators=(',',':')),flush=True)
    assert next(oracle,None) is None

if __name__=='__main__':
    assert __debug__
    run(int(sys.argv[1]),Path(sys.argv[2]).resolve())

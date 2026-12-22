"""Replay A04 using the frozen A02 bench with passive timing probes."""
from pipeline import *
from check import unpack,sha
import json,subprocess

def jobs(n):
    for kind in KINDS:
        for route in ROUTES:
            for i,x in enumerate(inputs(n)):
                j=build(n,kind,x,route,i==0)
                states=list(trace(j))
                reference=spec(n,kind,x)
                assert [t[3 if kind=='integrate' else 0] for t in states[j['seam']-1]]==reference[0]
                replies=frames(j,states)
                assert observe(j,replies)==list(reference)[-(2 if route=='checkpoint' else 1):]
                yield j,states,replies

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
    tests=list(jobs(n))
    cpp=[]
    with (d/'stim').open('w') as f:
        for ix,(j,states,replies) in enumerate(tests):
            print(ix,len(replies),file=f)
            for p,r in zip(j['packets'],replies,strict=True):
                print(len(p),len(r),*p,file=f)
            args=[n,6,0,1,len(states),*j['weights'],*(v for t in j['grid'] for v in t),*j['words']]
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
        assert loads==[(16*(i//n)+i%n,raw([t])) for i,t in enumerate(j['grid'])]
        ev=iter(t for t in lines if t[0] in ('I','S','P','D'))
        edges=[(int(t[1])//10,int(t[2])) for t in lines if t[0]=='E']
        assert [v for _,v in edges]==[1,0]*(len(edges)//2)
        events=[]
        g=j['grid']
        for w,h in zip(j['words'],states,strict=True):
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
        assert len(edges)==2*(1 if j['route']=='flat' else 2+int(n==7 and j['kind']=='integrate'))
        # Exclude host gaps between Y transactions. Include internal descriptor transitions.
        split=j['route'] in ('checkpoint','staged')
        groups=[events[:j['seam']],events[j['seam']:]] if split else [events]
        spans=[group[-1][4]-group[0][1] for group in groups]
        outer=edges[-1][0]-edges[0][0]-(edges[-2][0]-edges[-3][0] if split else 0)
        assert outer>=sum(spans)
        rec={k:j[k] for k in ('n','kind','route','cold','seam','memory','weights')}
        rec.update(index=ix%3,requests=[p.hex() for p in j['packets']],responses=[r.hex() for r in replies],
                   events=events,spans=spans,outer=outer,busy=[t-edges[0][0] for t,v in edges],
                   counts=[sum(a[0]!=b[0] for a,b in zip(old,new)) for old,new in zip([j['grid']]+states,states)])
        print(json.dumps(rec,separators=(',',':')),flush=True)
    assert next(oracle,None) is None

if __name__=='__main__':
    assert __debug__
    run(int(sys.argv[1]),Path(sys.argv[2]).resolve())

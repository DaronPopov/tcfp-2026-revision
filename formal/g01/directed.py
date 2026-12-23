"""Pin-level one-hot directions, simultaneous work, resets and stalled transfers."""
import hashlib,os,json
from pathlib import Path
import cocotb
from cocotb.triggers import Timer
from oracle import adj,bits,check,observe
@cocotb.test()
async def directed(d):
    p=Path(os.environ['PROFILE'])
    h=hashlib.sha256((p/'graph.json').read_bytes()).hexdigest()
    assert h==(p/'verified').read_text().strip()
    n=int(p.name[-1]);shape=p.name[1:3];track=p.name[0]
    check(json.loads((p/'graph.json').read_text()),n,shape,track)
    async def edge():
        await Timer(2,unit='ns');d.clk.value=1
        await Timer(2,unit='ns');d.clk.value=0
        await Timer(1,unit='ns')
    async def reset():
        d.rst.value=1
        for _ in range(2):
            await edge()
            assert not d.response.value and not d.ready.value
        d.rst.value=0;await edge()
        assert d.ready.value and not d.configured.value
    async def put(raw,epoch,ring,init):
        assert d.ready.value
        d.samples.value=raw;d.expected.value=epoch&255;d.ring.value=ring
        d.init_req.value=init;d.valid.value=1
        await edge();d.valid.value=0
        assert not d.ready.value
    async def reply():
        for _ in range(30):
            assert not d.ready.value
            if d.response.value:return
            await edge()
        assert False,'timeout'
    async def take():
        d.take.value=1;await edge();d.take.value=0
        assert d.ready.value and not d.response.value
    def snapshot():
        return [int(s.value) for s in (d.exposed,d.trip,d.epoch,d.cleared,d.delta,d.error,d.configured,d.ticks)]
    for s in (d.clk,d.take,d.valid,d.ring,d.samples,d.init_req,d.expected):s.value=0
    await reset()
    count=0
    for ring in [0,1]:
        out=adj(n,shape,track,ring)
        # Init ignores even all-high on threshold, and invalid tags do not consume epoch.
        await put(int.from_bytes(bytes([127])*n*n,'little'),88,ring,1)
        await reply();assert snapshot()[:7]==[0,0,0,0,0,0,1];await take()
        for tag,bad in [(1,ring),(0,1-ring)]:
            await put(10,tag,bad,0);await reply()
            assert d.error.value and not d.epoch.value and not d.exposed.value
            await take()
        prior=set()
        inputs=[set(),set(range(n*n)),set(),{0,1,n},{1,n},{n},set()]
        for i in range(n*n):inputs.extend([{i},set()])
        inputs+=[{0,n*n-1}, {0,n*n-1},set()]
        if n==2:inputs.extend([{0} if t%2 else set() for t in range(513)])
        for t,on in enumerate(inputs):
            raw=sum((10 if i in on else 9)<<(8*i) for i in range(n*n))
            src,target,trip=observe(n,out,raw,False)
            await put(raw,t,ring,0)
            await reply()
            before=snapshot()
            assert before[:7]==[bits(target),trip,(t+1)&255,int(ring and bool(prior-src)),bits(prior^src),0,1]
            if t==3:
                # Offer next legal frame continuously across 50 stalled edges.
                d.valid.value=1;d.expected.value=t+1
                d.samples.value=sum((10 if i in inputs[t+1] else 9)<<(8*i) for i in range(n*n))
                for _ in range(50):
                    await edge()
                    assert not d.ready.value and d.response.value and snapshot()==before
            await take();count+=1;prior=src
        await put(10,len(inputs),ring,0)
        await edge();await edge()
        assert not d.response.value
        await reset()
        await put(10,len(inputs),ring,0);await reply()
        assert d.error.value and not d.configured.value
        await reset()
    d._log.info('PASS %s %s %d edits',p.name,h,count)

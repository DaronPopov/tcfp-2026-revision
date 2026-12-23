"""Decode the actual emitted Verilog literals independently of generate.pack."""
import hashlib,json,re,sys
from pathlib import Path
from oracle import check,expected
from streams import write

def unpack(p):
    n=int(p.name[-1]);m=n*n
    track=p.name[0];shape=p.name[1:3]
    g=json.loads((p/'graph.json').read_bytes())
    h=hashlib.sha256((p/'graph.json').read_bytes()).hexdigest()
    check(g,n,shape,track)
    assert h==(p/'verified').read_text().strip()
    lines=(p/'ports.svh').read_text().splitlines()
    assert lines[0].split()==['//',g['id'],h]
    d,iw,cap=map(int,re.fullmatch(r'localparam integer D=(\d+),IW=(\d+),CYCLIC_CAP=(\d+);',lines[1]).groups())
    assert (d,iw)==(int(shape[1]),(m-1).bit_length())
    assert f'if(N!={n})' in lines[2]
    body={}
    for line in lines[3:]:
        high,name,width,hexadecimal=re.fullmatch(r"localparam \[(\d+):0\] (\w+)=(\d+)'h([0-9a-f]+);",line).groups()
        assert int(high)+1==int(width)
        body[name]=format(int(hexadecimal,16),'0'+width+'b')[::-1]
        assert len(body[name])==int(width)
    assert len(body)==5 and len(body['SOURCE'])==iw*m*d
    for mode in 'RC':
        assert len(body[mode+'_MASK'])==m*d
        assert len(body[mode+'_SEND'])==m
    arcs=expected(n,shape,track)
    def bit(name,i):return int(body[name][i])
    fired=[set(),set()]
    for u,pin,v,wrap,*active in arcs:
        pos=v*d+pin
        sender=int(body['SOURCE'][pos*iw:(pos+1)*iw][::-1],2)
        assert u==sender<m
        for j,mode in enumerate('RC'):
            assert active[j]==bit(mode+'_MASK',pos)
            if active[j]:fired[j].add(u)
    for j,mode in enumerate('RC'):
        assert fired[j]=={u for u in range(m) if bit(mode+'_SEND',u)}
    # Independent cap from the quotient formulas for E, S4 and Moore.
    # For H6 use unlabeled all-source wave growth on this finite patch.
    wave={0};depth=0
    while True:
        new=wave|{v for u,_,v,_,_,c in arcs if c and u in wave}
        if new==wave:break
        wave=new;depth+=1
    assert cap==depth+1 and len(wave)==(m if track=='N' else n)
    if track=='E':assert cap==n
    elif shape=='S4':assert cap==2*(n//2)+1
    elif d==8:assert cap==n//2+1
    return dict(profile=p.name,hash=h,degree=d,id_bits=iw,pins=d*m,source_bits=iw*m*d,
                ranked=body['R_MASK'].count('1'),cyclic=body['C_MASK'].count('1'),
                ranked_publishers=len(fired[0]),cyclic_publishers=len(fired[1]),cap=cap)

def audit(root):
    rows=[unpack(p) for p in sorted((root/'profiles').iterdir())]
    assert len(rows)==21
    write(root/'tables/wiring.csv',rows)
    print(len(rows),'qualified profiles',sum(r['pins'] for r in rows),'pin assignments')
if __name__=='__main__':audit(Path(sys.argv[1]))

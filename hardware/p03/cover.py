"""Decode the two satisfiable histories and validate non-vacuous handshakes."""
import sys
blocks=open(sys.argv[1]).read().split('SAT solving finished - model found:')[1:]
assert len(blocks)==2
print('case,t,valid,ready,take,response,cleared,pending,move,exposed,epoch,rst')
for idx,s in enumerate(blocks):
    steps=[{} for _ in range(33)]
    for row in s.splitlines():
        fields=row.split()
        if len(fields)==5 and fields[0].isdigit() and fields[1].startswith(chr(92)):
            steps[int(fields[0])-1][fields[1][1:]]=int(fields[2])
    for t,sig in enumerate(steps):
        if t==0:continue
        print('retain' if idx else 'remove',t,*[sig[k] for k in 'valid ready take response cleared pending move exposed epoch rst'.split()],sep=',')
    assert all(steps[t]['ready'] and steps[t]['valid'] for t in (2,7,16,25,28))
    assert steps[14]['response'] and not steps[14]['take'] and steps[15]['exposed']==5
    assert steps[23]['exposed']==(5 if idx else 0) and steps[23]['cleared']==1-idx
    assert steps[32]['response'] and steps[32]['exposed']==0

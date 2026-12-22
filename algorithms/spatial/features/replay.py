"""Use the unchanged A04 simulator adapter including full native event checks."""
from features import *
import replay as bench

def trials(n):
    x=dataset(8,8,'fixture')
    for j in jobs(n,x):
        states=list(trace(j))
        yield j,states,fixture(j,states)

assert __debug__
bench.jobs=trials
bench.run(int(sys.argv[1]),Path(sys.argv[2]).resolve())

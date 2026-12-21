from pathlib import Path
import sys,gzip
old,stage=map(Path,sys.argv[1:])
def read(root):return gzip.decompress((root/'NER-05/results/grid.gz').read_bytes())
trace=read(stage)
suffix=b'/NER-04/emulator/tests/mapped.sv:88: $finish called at 1425070 (1s)\n'
assert trace.endswith(str(stage).encode()+suffix)
assert trace.count(str(stage).encode())==1
assert trace.replace(str(stage).encode(),str(old).encode())==read(old)
print('Matched entire trace after rebasing only the final $finish source prefix')

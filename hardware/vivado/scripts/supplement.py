"""Keep original constant sequence metadata as an additional FIFO replay."""
from bench import *
import re
w=Path(sys.argv[1]).resolve()
prep(w)
assert 'six alternate' in bench(w,'edges')
src=sp.check_output(['git','-C',ROOT.parent/'NER-02','show','f14e2db:tests/rollover.sv'])
(w/'original.sv').write_bytes(src)
call([os.getenv('IVERILOG','iverilog'),'-g2012','-s','rollover','-o','fifo','original.sv',*json.load(open(ROOT/'baseline/provenance.json'))['batch']],w,'original.compile')
call([os.getenv('VVP','vvp'),'fifo'],w,'original.log',180)
assert re.search(r'accepted +65540 dispatched +65540 completed +65540 full_cycles +[1-9]\d* mismatches +0 free 16 last +65539 read +65539',(w/'original.log').read_text())
print('PASS')

"""Apply narrow G01 interface substitutions to the frozen P04 drivers, in scratch."""
from pathlib import Path
import sys
def adapt(dest):
    dest.mkdir()
    def write(name,*pairs):
        text=Path('hardware/p04',name).read_text()
        for a,b in pairs:
            assert a in text,(name,a)
            text=text.replace(a,b)
        (dest/name).write_text(text)
    write('window.py',("root/'research/p03/streams.csv'","raw/'streams.csv'"),
          ("root.joinpath('hardware/p03/live_test.sv')","raw.parent/'test.sv'"),
          ("tb=raw.parent/'test.sv'.read_text()","tb=(raw.parent/'test.sv').read_text()"),
          ("(317,'leaf','run')","(317,'leaf','run'),(313,'loss','run'),(317,'loss','run')"))
    write('sim.sh',('python3 hardware/p04/window.py','python3 "$drivers/window.py"'))
    write('power.tcl',('if {[string match leaf*_run $key] &&',
                       'if {([string match leaf*_run $key] || [string match loss*_run $key]) &&'))
    write('report.py',("'p03_live'","'g01_live'"),
          (r'x(_reg)?\[',r'x(_reg)?(\[|_\d|:)'))
    for name in ['audit.py','names.py','validate.py']:write(name)
if __name__=='__main__':adapt(Path(sys.argv[1]))

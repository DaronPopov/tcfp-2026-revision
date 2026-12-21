"""Compare a fresh frozen CLI to archived simulator events without rewriting fixtures."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
from recover import traces
import sys

with TemporaryDirectory() as d, open('fixtures/stim') as stim:
    case = Path(d)/'program.hex'
    for idx, events in enumerate(traces()):
        assert int(next(stim).split()[0]) == idx
        case.write_text(''.join(bytes(map(int,next(stim).split()[1:])).hex()+'\n' for _ in range(5)))
        out = check_output([sys.argv[1],'program',case],text=True).splitlines()
        assert [r.split()[2:] for r in out if r.startswith('step')] == [r[1:] for r in events['D']]
        assert ''.join(r.split()[1] for r in out if r.startswith('reply')) == ''.join(r[1] for r in events['T'])
    assert idx == 1051 and not stim.read()
    print('Fresh CLI matched all 1052 archived runs')

"""Read-only consistency checks for the retained NER-06 evidence."""
from pathlib import Path
import csv, hashlib, re
r = Path('results')
def log(name):
    return (r/name).read_text()
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def require(name,*fragments):
    text = log(name)
    for part in fragments:
        if part not in text:
            raise ValueError((name,part))
    return text
if not __debug__:
    raise RuntimeError('Assertions required')
require('final-audit.log', 'PASS 54 theorems', digest(r/'words'))
assert len(log('axioms.txt').splitlines()) == 54
assert all(line.split()[1]=='standard' for line in log('axioms.txt').splitlines())
assert log('recheck2.log').count('DONE (PASS')==5
require('fresh.log','Matched every stim event','Matched every negative event',
        'Matched seven families, 112 runs','Matched golden traces in iv','Matched golden traces in xs')
proof = require('proof.log','PASS schedule','15859 edges 792 bytes 21 done')
other = require('extra.log','15827 edges 7 commands 792 replies','15859 edges 21 commands 792 replies')
for s in (proof,other):
    assert s.count('s VERIFIED') == s.count('s UNSATISFIABLE') == 2
columns = re.findall(r'^([0-9a-f]{64})  col([0-6]).cnf$', proof, re.M)
assert len(set(columns))==7 and len({d for d,i in columns})==1
for name in ('result.cnf','result.drat'):
    match = re.search(r'^([0-9a-f]{64})  '+re.escape(name)+'$',proof,re.M)
    assert match and match[1] in log('cert.log')
with open('COMMAND_TRACE.csv') as f:
    trace = list(csv.DictReader(f))
assert len(trace)==21 and int(trace[-1]['done'])-int(trace[0]['issue'])==507
for i,row in enumerate(trace):
    op = i%3
    assert row['hex']==('44a','42b','4c8')[op]
    t=3631+73*(i//3)+(0,25,49)[op]
    end=t+20+(op==0)
    assert [int(row[k]) for k in list(row)[2:]]==[t,t+1,t+9,end-1,end,end+1]
require('implementation.log','Independent batch complete')
for item in log('implementation/checksums').splitlines():
    sha,file=item.split()
    if file.endswith('.rpt'):
        assert digest(r/'implementation'/Path(file).name)==sha
require('implementation/routes.rpt','204927','routing errors.......... :           0')
table=log('implementation/timing_summary.rpt').split('WNS(ns)',1)[1].splitlines()[2].split()
assert [table[k] for k in (0,1,2,4,5,6)]==['0.038','0.000','0','0.031','0.000','0']
require('routed.log','RX 0 42','RX 1 07','RX SMOKE PASS 2')
print('PASS retained proof, trace, regression, routed reports and functional RX evidence')
require('synth2.log','Built simulation snapshot synth2','Netlist progress 111001 ns','Exit status: 124')
timed=require('corners.log','Starting slow -sdfmax','Starting fast -sdfmin')
assert timed.count('Exit status: 124') == 2 and 'RX SMOKE PASS' not in timed
print('Confirmed recorded netlist limitations')

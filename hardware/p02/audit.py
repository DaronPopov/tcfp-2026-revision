"""Recheck committed STA tables and performance classifications without Vivado."""
import csv
import re
from decimal import Decimal as D
from pathlib import Path

root = Path('research/p02')
if not __debug__:
    raise SystemExit("assertions required")
for name in ['b12','repeat2','b22','f2','b27','alt7']:
    build = root/name
    report = (build/'timing.rpt').read_text()
    route = (build/'route.rpt').read_text()
    fields = report.split('WNS(ns)',1)[1].splitlines()[2].split()
    wns,tns,setup,_,whs,ths,hold = map(D, fields[:7])
    assert 'Design State : Routed' in report
    assert all(re.search(r'\b'+corner+r'\s+Yes\s+Yes',report) for corner in ['Slow','Fast'])
    assert all('checking '+check+' (0)' in report for check in
               ['unconstrained_internal_endpoints','no_input_delay','no_output_delay'])
    assert whs>=0 and ths==hold==0
    if name=='b27':
        assert wns<0 and tns<0 and setup==173
    else:
        assert wns>=0 and tns==setup==0
    nets = [int(re.search(key+r'\.*\s*:\s*(\d+)',route)[1]) for key in
            ['of routable nets','of fully routed nets','of nets with routing errors']]
    assert nets[0]==nets[1]>0 and nets[2]==0
    if name!='repeat2':
        assert 'No valid timing exceptions' in (build/'exceptions.rpt').read_text()
        for line in (build/'io.txt').read_text().splitlines():
            direction,kind,_,total,_,seen,_,slack = line.split()
            if total!=seen:
                assert direction=='in' and f'{kind} {total} inputs missing 0' in (build/'starts.txt').read_text()
            assert D(slack)>=0 or name=='b27'
    print(name,wns,whs,nets[0])

def rows(name):
    with open(root/name) as f:
        yield from csv.DictReader(f)
tests=[e for e in rows('summary.csv') if e['seed']=='828' and e['cadence']=='1'
       and e['variant']=={'2':'B1','7':'B2'}[e['side']]]
assert len(tests)==6
for e in tests:
    assert int(e['service'])==int(e['busy'])+16
    assert 5*int(e['busy'])>6*int(e['P01'])
    assert 2*int(e['busy'])<=int(e['A08'])
    subset=[j for j in rows('ledger.csv') if all(e[k]==j[k] for k in ['side','job','variant','seed'])]
    assert len(subset)==16
    assert sum(int(j['writes']) for j in subset)==int(e['writes'])
for b in rows('budgets.csv'):
    if b['scenario']=='routed OOC':
        assert D(b['service_ns'])>D(b['reference_ns'])
        assert D(b['projected_ns_1Gbps'])==D(b['service_ns'])+D(b['min_wire_ns_1Gbps'])
print('Checked selected windows, failed retention and failed CPU parity')

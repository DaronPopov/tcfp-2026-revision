"""Recompute duration and energies in decimal SI. Pair before aggregating."""
from decimal import Decimal as D
import csv,sys,re,statistics
from pathlib import Path
d=Path(sys.argv[1])
data={(r['tag'],r['window']):r for r in csv.DictReader(open(d/'windows.csv'))}
def get(r,k):return D(r[k])
def ratio(a,b,k):return get(a,k)/get(b,k)
def check(r):
    ns=get(r,'cycles')*get(r,'ps')/1000
    assert ns==get(r,'ns')
    for t in ['dyn','static','total']:
        val=get(r,t+'_mW')*ns/1000
        assert abs(val-get(r,t+'_nJ'))<D('1e-7')
        if int(r['results']):assert abs(val/get(r,'results')-get(r,t+'_per'))<D('1e-7')
def fmt(v):return str(round(v,8))
w=csv.writer(open(d/'pairs.csv','w'),lineterminator='\n')
w.writerow('profile window event_ns early_ns parity_power_ratio dyn_power_ratio total_power_ratio dyn_energy_ratio total_energy_ratio dyn_difference_nJ total_difference_nJ'.split())
for (tag,k),a in data.items():
    check(a)
    if not tag.startswith('event'):continue
    b=data[tag.replace('event','early'),k]
    for key in ['input','output','results','ps']:assert a[key]==b[key]
    if k!='ambient':assert a['junction_C']==b['junction_C']
    t=ratio(b,a,'ns')
    for j in ['dyn','total']:
        assert abs(ratio(a,b,j+'_nJ')-ratio(a,b,j+'_mW')/t)<D('0.000001')
    w.writerow([tag[5:],k,a['ns'],b['ns'],fmt(t),*[fmt(ratio(a,b,v)) for v in ('dyn_mW','total_mW','dyn_nJ','total_nJ')],*[fmt(get(a,v)-get(b,v)) for v in ('dyn_nJ','total_nJ')]])
s=csv.writer(open(d/'regimes.csv','w'),lineterminator='\n')
s.writerow('side case histories event_cycles early_cycles event_dyn_nJ_per early_dyn_nJ_per event_total_nJ_per early_total_nJ_per dyn_ratio min_dyn median_dyn max_dyn total_ratio min_total median_total max_total'.split())
for n in '27':
    for case in 'stable one two row all cluster leaf root alternate loss ring pooled'.split():
        def group(a):
            return [r for (t,k),r in data.items() if t==a+n+'net' and re.fullmatch('([a-z]+)31[137]_run',k) and not k.startswith('hot') and (case=='pooled' or k.startswith(case+'3'))]
        x,y=group('event'),group('early')
        assert len(x)==len(y)==(33 if case=='pooled' else 3)
        def total(g,k):return sum(get(r,k) for r in g)
        def dist(k):
            z=[ratio(a,b,k) for a,b in zip(x,y)]
            return [fmt(v) for v in (total(x,k)/total(y,k),min(z),statistics.median(z),max(z))]
        s.writerow([n,case,len(x),total(x,'cycles'),total(y,'cycles'),*[fmt(total(g,k)/total(g,'results')) for k in ['dyn_nJ','total_nJ'] for g in [x,y]],*dist('dyn_nJ'),*dist('total_nJ')])

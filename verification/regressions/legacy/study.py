"""Single tap, externally sequenced. Count real simulator edges separately."""
import csv,statistics,collections
from fractions import Fraction
from pathlib import Path
for src in ['NER-03/qualification','NER-04/research/evaluation']:
    rows=list(csv.DictReader(open(Path('..')/src/'convergence-results.csv')))
    print(src,collections.Counter((r['split'],r['work']) for r in rows))
    for family in ['primary','all']:
        sub=[r for r in rows if r['split']=='held' and r['work']=='W01' and (family=='all' or r['group']==family)]
        residual=[float(r['residual']) for r in sub]
        print(family,len(sub),sum(int(r['hit']) for r in sub),min(residual),statistics.median(residual),max(residual))
out=Path('results')
with (out/'half.csv').open('w') as f:
    write=csv.writer(f)
    write.writerow(['start','step','word','ideal_raw','error_raw'])
    errors=[]
    for x in range(-128,129):
        y=x
        for n in range(1,17):
            y//=2
            ideal=Fraction(x,2**n)
            err=abs(y-ideal)
            assert err<1
            write.writerow([x,n,y,ideal,err])
        errors.append(err)
    print('half',len(errors),errors.count(0),min(errors),statistics.median(errors),max(errors))

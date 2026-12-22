"""Check the published counts against the raw records; no simulation required."""
import csv,json,re
from pathlib import Path
from model import decode

root=Path('research/spatial')
runs=[json.loads(x) for x in (root/'rtl.jsonl').read_text().splitlines()]
registry=list(csv.DictReader(open('algorithms/spatial/registry.csv')))
for n in (7,2):
    rows={x['id']:x for x in runs if x['side']==n}
    print(n,'programs',len(rows),'unique initial grids',len({str(x['grid']) for x in rows.values()}),
          'commands',sum(len(x['events']) for x in rows.values()))
    for item in registry:
        selected=rows[item['rtl_id_prefix']+'pair0']
        assert selected['body']==[int(s,16) for s in item['body_hex'].split()]
        assert selected['repeat']==int(item['rounds'+str(n)])
        assert selected['events'][-1][-1]==rows[item['rtl_id_prefix']+'pair1']['events'][-1][-1]
    for stem,baseline in [('prefix','prefix'),('split','split-baseline')]:
        x,y=rows[baseline],rows[stem+'-matched']
        assert (x['grid'],x['weights'])==(y['grid'],y['weights'])
        print(stem,x['span'],'to',y['span'])
    for row in rows.values():
        words=row['body']*row['repeat']
        assert len(words)==len(row['events'])
        for word,e in zip(words,row['events']):
            assert decode(word)==decode(int(e[0],16)) and e[0]==f'{word:08x}'
        assert row['rx']==37+2+17*n*n+2*(2+n*n)+3+4*len(row['body'])+11
        assert row['tx']==9+32*n*n
        if row['body']==[0x44a,0x4e8]:
            assert row['span']==41*row['repeat']+(4 if n==7 else 3)*(len(words)-1)
    for w in (-1,0x44d,0x444a,0x8000044a,0x54a):
        try:
            decode(w)
        except ValueError:
            continue
        raise AssertionError(w)
names={r['name'] for r in csv.DictReader(open('formal/registry/index.csv')) if r['category']=='theorem'}
hardware=set(json.load(open('formal/registry/hardware.json')))
new=set(re.findall(r'^theorem (\w+)',Path('formal/spatial/Spatial.lean').read_text(),re.M))
trust=(root/'axioms.txt').read_text()
assert set(re.findall(r"'Spatial\.(\w+)'",trust))==new
assert 'sorryAx' not in trust
assert (len(names),len(hardware),len(names & hardware))==(54,22,0)
print('R01',len(names),'H files',len(hardware),'overlap by qualified name',len(names & hardware),'A01',len(new))

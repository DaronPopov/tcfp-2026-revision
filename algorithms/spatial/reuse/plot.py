"""Render matched measurements as portable, deterministic SVG without plot libraries."""
import csv
from pathlib import Path

rows=list(csv.DictReader(Path('research/reuse/paired.csv').open()))
colors=['#324761','#008075','#c3592c']
ink='#152f46'
def text(x,y,msg,size=15,col=ink,bold=400,anchor='start'):
    print(f'<text x="{x}" y="{y}" fill="{col}" font-size="{size}" font-weight="{bold}" text-anchor="{anchor}">{msg}</text>')

def bar(x,y,width,height,color):
    print(f'<rect x="{x}" y="{y}" width="{width:.2f}" height="{height}" rx="2" fill="{color}"/>')

def profile(n):
    data=[r for r in rows if int(r['side'])==n and r['kind']=='prefix']
    positions=[r for r in data if r['label'].startswith('position')]
    policies=['full','plain','seed']
    def at(r,k):
        return [int(r[p+'_'+k]) for p in policies]
    def sums(k):
        return [sum(x) for x in zip(*(at(r,k) for r in data))]
    print('<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="935" viewBox="0 0 1050 935" font-family="DejaVu Sans, sans-serif">')
    bar(0,0,1050,935,'#f6f9fa')
    label='H05-C' if n==2 else 'A200T-P1'
    text(35,43,f'{label}   /   {n} × {n} inclusive prefixes',25,ink,700)
    text(35,71,'Single replacements down column zero. All outputs read on every version. Digital controller runs only.')
    for i,l in enumerate(['Resident full','Propagation','Host-seeded']):
        bar(35+300*i,91,17,14,colors[i])
        text(62+300*i,104,l)
    text(35,148,'Issue to retirement · clocks',18,ink,700)
    text(550,148,'Native commands · tile receipts',18,ink,700)
    for j,r in enumerate(positions):
        y=178+46*j
        text(35,y+7,'r'+str(j))
        for i,v in enumerate(at(r,'cycles')):
            bar(75,y-12+11*i,300*v/at(r,'cycles')[0],8,colors[i])
        text(390,y+7,' / '.join(map(str,at(r,'cycles'))),14)
        text(550,y+7,' / '.join(map(str,at(r,'cmd'))),14)
        text(720,y+7,' / '.join(map(str,at(r,'commits'))),14)
        text(1010,y+7,r['budget_sites']+' sites',14,ink,400,'end')
    if n==2:
        text(35,307,'With only two rows, an endpoint edit has no downstream work.')
        text(35,334,'The seeded method still writes the new tile through the controller and queries the full grid.')
    text(35,518,'Edited inputs, structural closure and observed work',18,ink,700)
    text(35,546,'Case',14)
    for x,l in zip([205,335,480,615,770,915],['Edits','Reachable','Changed p','Seed clocks','Receipts','Bytes']):
        text(x,546,l,14)
    for j,r in enumerate(x for x in data if x['label'] in ('independent','dense','held0','held1','held2','held3')):
        y=571+23*j
        text(35,y,r['label'],14)
        for col,v in zip([205,335,480,615,770,915],[r['edits'],r['budget_sites'],r['phase_diff'],r['seed_cycles'],r['seed_commits'],int(r['seed_rx'])+int(r['seed_tx'])]):
            text(col,y,v,14)
    text(35,740,f"All {len(data)} versions · initialization and fallback included",18,ink,700)
    for j,(l,values) in enumerate([('Clocks',sums('cycles')),('Wire bytes',[a+b for a,b in zip(sums('rx'),sums('tx'))])]):
        x=35+j*515
        text(x,775,l,14)
        for i,v in enumerate(values):
            bar(x,792+i*25,335*v/max(values),14,colors[i])
            text(x+352,805+i*25,str(v),14)
    counts=[sum(r['delta']==v for r in data) for v in ('safe','reject')]
    text(35,898,f'Delta certificate: {counts[0]} safe, {counts[1]} rejected. One forced fallback per policy. Zero observed mismatches.')
    text(35,920,'The certificate is diagnostic. Neither repair policy depends on it.',13)
    print('</svg>')

if __name__=='__main__':
    import sys
    profile(int(sys.argv[1]))

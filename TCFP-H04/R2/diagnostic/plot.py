import csv
from pathlib import Path
rows=list(csv.DictReader(open('diagnostic/analysis/comparison.csv')))
cases=[('Add',16),('Multiply',18),('Broadcast',4),('Prefix',0),('Row scan',next(int(r['fixture']) for r in rows if r['family']=='row')),('Autonomous prefix',1043)]
data={int(r['fixture']):r for r in rows}
print([(n,k,data[k]['family'],data[k]['R2_phys']) for n,k in cases])
assert all(int(data[i]['R2_phys'])==t for (_,i),t in zip(cases,[20,21,44,142,142,18684]))
out=['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="475" viewBox="0 0 920 475"><rect width="100%" height="100%" fill="#f8fafc"/><g font-family="sans-serif" font-size="16" fill="#14283b">']
def label(x,y,s,size=16,bold=False):
 out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}">{s}</text>')
label(32,42,'H04-R2   |   Matched program windows',25,True)
label(32,73,'Fabric clocks from first issue to last retirement. Diagnostic replay after failed first access.')
for x,s in [(32,'Fixture'),(285,'Commands'),(430,'H02 board'),(565,'R2 model'),(690,'R2 board'),(825,'Delta')]:label(x,121,s,16,True)
for j,(name,i) in enumerate(cases):
 r=data[i];y=156+40*j
 out.append(f'<path d="M32 {y+11} H882" stroke="#d4dfe8"/>')
 for x,s in [(32,f'{name}  ·  {i}'),(285,r['commands']),(430,r['H02_phys']),(565,r['model']),(690,r['R2_phys']),(825,str(int(r['R2_phys'])-int(r['H02_phys'])))]:label(x,y,s,17,x==690)
label(32,410,'All 1,632 paired executions matched. Physical startup qualification failed.',17,True)
label(32,442,'H03-C simulation excluded. No H04-C image was run. USB and telemetry are outside the window.')
Path('diagnostic/analysis/matched.svg').write_text(''.join(out)+'</g></svg>')

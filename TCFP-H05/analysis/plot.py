import csv,statistics
from pathlib import Path
def rows(p):return list(csv.DictReader(open(p)))
r=rows('analysis/comparison.csv')
c=rows('C/analysis/comparison.csv') if Path('C/analysis/comparison.csv').exists() else []
smoke={x['fixture']:x['C'] for x in rows('C/analysis/smoke.csv')}
doc=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="556" viewBox="0 0 1000 556"><rect width="100%" height="100%" fill="#f7f9fc"/><g font-family="sans-serif" fill="#172840">']
def label(x,y,t,size=16):
 doc.append(f'<text x="{x}" y="{y}" font-size="{size}">{t}</text>')
label(30,45,'Basys 3   /   First issue to last retirement',28)
label(30,80,'Fabric clocks by fixture. R2 is the separately authorized H04 diagnostic replay.',17)
for x,t in zip((30,252,362,475,594,727,846),('Workload','Commands','H02','H04 R2','H03 C sim','H05 R','H05 C' if c else 'C smoke')):label(x,126,t)
for j,(i,name) in enumerate([(16,'Add'),(17,'Subtract'),(18,'Multiply'),(20,'Divide sample'),(4,'Broadcast'),(0,'Column prefix'),(28,'Row scan'),(1043,'Prefix batch')]):
 group=[x for x in r if int(x['fixture'])==i]
 t=group[0]
 a=[x for x in c if int(x['fixture'])==i]
 assert all(x==t for x in group)
 y=169+42*j
 doc.append(f'<path d="M30 {y+10} H965" stroke="#cad3e0"/>')
 for x,v in zip((30,252,362,475,594,727,846),[name,t['commands'],t['H02'],t['H04_R2_diagnostic'],t['H03_C_sim'],t['measured'],a[0]['measured'] if a else smoke.get(str(i),'Unrun')]):label(x,y,v,18)
label(30,516,'Nominal 50 MHz. Setup, readout and telemetry excluded. No oscillator calibration.')
Path('analysis/windows.svg').write_text(''.join(doc)+'</g></svg>')

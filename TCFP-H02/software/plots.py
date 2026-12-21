from pathlib import Path
import csv,statistics as st,math
root=Path('results')
def table(key):return list(csv.DictReader((root/(key+'.csv')).open()))
program=[r for r in table('program-cycles') if r['epoch']=='2']
def chart(name,title,legend,data,scale):
 out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 850 {115+len(data)*38}" font-family="sans-serif" fill="#183146"><rect width="100%" height="100%" fill="white"/><text x="24" y="35" font-size="21" font-weight="bold">{title}</text><text x="24" y="63" font-size="14">{legend}</text>']
 for i,(label,a,b) in enumerate(data):
  y=92+i*38
  out.append(f'<text x="24" y="{y+6}" font-size="14">{label}</text>')
  for j,val in enumerate([a,b]):
   color=['#006c72','#924700'][j]
   out.append(f'<rect x="210" y="{y+j*11-9}" width="{val*430/scale}" height="8" fill="{color}"/>')
  out.append(f'<text x="662" y="{y+6}" font-size="14">{a:,.3f} / {b:,.3f}</text>')
 out.append('</svg>');(root/(name+'.svg')).write_text('\n'.join(out))
data=[]
for name,i in [('Column prefix',0),('Short control',2),('Broadcast',4),('Half weight',5),('Direction',8),('Mixed division',12),('Add',16),('Multiply',18),('Row',28)]:
 r=program[i]
 data.append((name,int(r['observed_span']),int(r['model_span'])))
chart('latency','Issue to final done · fabric cycles','Teal physical and amber model. One specified fixture per row, epoch 2.',data,150)
data=[]
for k in [1,4,16,64,256]:
 x=[r for r in program if r['family']=='prefix0x'+str(k)]
 assert len(x)==30
 a=sum(int(r['commands']) for r in x)*50/sum(int(r['observed_span']) for r in x)
 data.append((f'{k} passes, {3*k} commands',a,3*k*50/(73*k-4)))
chart('batch','Autonomous prefix stream · million commands/s','Teal measured windows at nominal 50 MHz and amber model. Includes internal handoffs only.',data,2.3)
host=[]
for key in ['prefix','row','broadcast','half','alu']:
 x=[r for r in program if r['family']==key]
 host.append((key,st.median(int(r['host_ns'])/1e6 for r in x),st.median((int(r['telemetry_ns'])+int(r['host_ns']))/1e6 for r in x)))
chart('host','Host latency · median ms','Teal six ordinary exchanges and amber including telemetry. Independent medians.',host,140)

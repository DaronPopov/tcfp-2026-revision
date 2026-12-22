from pathlib import Path
import csv
p=Path('analysis')
def table(name):return list(csv.DictReader((p/(name+'.csv')).open()))
def draw(name,title,note,rows):
 items=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {110+len(rows)*46}" font-family="sans-serif" fill="#162f46"><rect width="100%" height="100%" fill="white"/><text x="20" y="36" font-size="24" font-weight="bold">{title}</text><text x="20" y="65" font-size="15">{note}</text>']
 for k,(label,x,y,scale) in enumerate(rows):
  pos=100+k*46
  items.append(f'<text x="20" y="{pos+4}" font-size="16">{label}</text>')
  for j,(v,color) in enumerate([(x,'#0b7285'),(y,'#aa5015')]):
   if v is None:continue
   items.append(f'<rect x="260" y="{pos-14+j*13}" width="{440*v/scale}" height="10" fill="{color}"/>')
  items.append(f'<text x="715" y="{pos+4}" font-size="16">{x:,}'+(' / '+format(y,',') if y!=None else '')+'</text>')
 items.append('</svg>');(p/(name+'.svg')).write_text('\n'.join(items))
d=table('digital');r=table('resources');s=table('attempts')
draw('timing','Paired latency · RTL simulation only','R1 teal / C1 orange in clocks. Separate scales for each row. Identical issue and done boundaries.',[(label,int(d[i]['R_I_D']),int(d[i]['C_I_D']),int(d[i]['R_I_D'])) for label,i in [('Add',16),('Broadcast',4),('Column',0),('Row',28),('256 passes',1043)]])
draw('throughput','Autonomous prefix passes · simulation only','Nominal commands/s at 50 MHz. R1 teal / C1 orange. C1 has no routed clock qualification.',[(d[i]['family'],round(float(d[i]['R_nominal_cmd_s'])),round(float(d[i]['C_nominal_cmd_s'])),2400000) for i in range(1039,1044)])
draw('fit','Routed implementation','H02 teal / R1 orange. Separate scales per row. Timing values in ns.',[(x,float(r[3][x]),float(r[7][x]),max(float(r[3][x]),float(r[7][x]))) for x in ('LUT','FF','DSP','BRAM','routed','setup','hold')])
draw('startup','Physical UART · no time-to-ready observation','Elapsed wait in ms before timeout. No response on either request. Neither interval measures FPGA initialization.',[(x['scope'],round(float(x['wait_ms']),3),None,700) for x in s])
draw('waterfall','Add · single command plus next issue','Elapsed clocks from issue. Each bar ends at the named rising edge. No extra edge for concurrent tile work.',[(a,b,None,24) for a,b in [('Coupling snapshot',1),('Coupling done',8),('Tile start',9),('ALU selection',15),('Commit',18),('Retirement',20),('Next issue (R1)',24)]])

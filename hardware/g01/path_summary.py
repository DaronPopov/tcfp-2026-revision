"""Attach measured STA delays to available arc endpoints. Preserve missing endpoints."""
import csv,re,sys,statistics as st
from collections import defaultdict
from pathlib import Path
from streams import write
def run(b,out):
    index={};states=[];groups=defaultdict(list)
    for d in sorted((b/'detail').glob('*[27]')):
        orig=b/'paths'/d.name/'paths.tsv'
        rows=list(csv.DictReader(open(d/'paths.tsv'),delimiter='\t'))
        if orig.exists():
            old=list(csv.DictReader(open(orig),delimiter='\t'))
            def fields(x):return sorted((r['from'],r['to'],r['delay'],r['slack']) for r in x)
            assert fields(rows)==fields(old)
        for row in rows:
            a,c=[int(re.search(r'site\[(\d+)\]',row[k])[1]) for k in ['from','to']]
            dst='pending' if '/pending_reg' in row['to'] else 'state'
            assert abs(float(row['delay'])-float(row['logic'])-float(row['net']))<.003
            key=(d.name,a,c,dst)
            if key not in index or float(row['slack'])<float(index[key]['slack']):index[key]=row
        resources={k:int(v) for k,v in (line.split() for line in (d/'resources.txt').read_text().splitlines())}
        states.append(dict(build=d.name,hash=(b/'profiles'/d.name[-4:]/'verified').read_text().strip(),
                           paths=len(rows),**resources))
    for item in csv.DictReader(open(out/'placement.csv')):
        build=item['build']
        if not (int(item['ranked']) or int(item['cyclic'])):continue
        for dst in ['state','pending']:
            r=index.get((build,int(item['u']),int(item['v']),dst))
            groups[build,item['hash'],item['port'],dst].append((item,r))
    table=[]
    for (name,h,p,dst),data in sorted(groups.items()):
        rows=[r for item,r in data if r]
        row=dict(build=name,hash=h,port=p,target=dst,arcs=len(data),found=len(rows),
                 mean_slice_L1=round(st.mean(int(i['slice_L1']) for i,r in data),3))
        for k in ['delay','logic','net','levels']:
            vals=[float(r[k]) for r in rows]
            row[k+'_mean']=round(st.mean(vals),4) if vals else ''
            row[k+'_max']=max(vals) if vals else ''
        table.append(row)
    write(out/'fabric.csv',states);write(out/'link_delay.csv',table)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))

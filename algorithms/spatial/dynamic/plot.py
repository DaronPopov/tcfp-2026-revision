import csv,math
from pathlib import Path
s=[r for r in csv.DictReader(Path('research/dynamic/cost.csv').open()) if r['seed']=='828']
print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 700" fill="#15334b" font-family="sans-serif"><rect width="1060" height="700" fill="#f4f8fa"/>')
def text(x,y,label,size=14):
    print(f'<text x="{x}" y="{y}" font-size="{size}">{label}</text>')
def bar(x,y,w,h,c):
    print(f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" fill="{c}"/>')
green='#006f69';blue='#405f92';rust='#ae4b25'
text(24,38,'Dynamic dependency maintenance   /   Held-out stream, 16 versions',23)
text(24,65,'R = ranked reachability     C = cyclic columns     F = signed flow     k = observation interval')
for i,title in enumerate(['End-to-end sensitivity · ms','Compute budget · log₁₀ ns per stream','Mask maintenance · % saved','Observation cost · encoded bytes']):
    x=22+520*(i%2);y=90+300*(i//2)
    bar(x,y,498,286,'white');text(x+14,y+28,title,18)
    text(x+14,y+52,['Zero wait / +1 ms per transaction, modeled','Measured CPU / busy × nominal period','Paired CPU ablation, k=1 / k=4. Line at 50%.','Actual simulated traffic, k=1 / k=4'][i])
    if i==2:bar(x+245,y+62,1,205,'#aaa')
    for j,r in enumerate(s[::2]):
        z=y+74+34*j
        text(x+14,z+11,r['side']+' '+{'reach':'R','ring':'C','flow':'F'}[r['job']])
        if i==2 and not r['mask_saving']:
            text(x+65,z+11,'No mask ablation for signed flow');continue
        for b in range(2):
            a=s[2*j+b]
            if i==0:v=float(r['plus_guard_ms' if b else 'total_ms']);w=v*1.18
            if i==1:v=float(r['compute_ns' if b else 'cpu_ns']);w=math.log10(v)*73
            if i==2:v=float(a['mask_saving'])*100;w=v*3.6
            if i==3:v=int(a['request'])+int(a['reply']);w=v*.018
            bar(x+65,z+b*13,w,9,(green,rust if i<2 else blue)[b])
            text(x+69+w,z+9+b*13,f'{v:.1f}' if i!=3 else v,11)
print('</svg>')

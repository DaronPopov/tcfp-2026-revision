import csv,re
from pathlib import Path
def get(n):
 root=Path.home()/f'.cache/tcfp-h0{n}/release'
 def text(name):return (root/(name+'.rpt')).read_text()
 def used(x):return float(re.search(r'^\| '+x+r' +\|\s*([\d.]+)',text('final'),re.M)[1])
 stats=list(map(float,text('signed').split('WNS(ns)',1)[1].splitlines()[2].split()))
 return [used(x) for x in ['Slice LUTs','Slice Registers','Slice','DSPs','Block RAM Tile']]+[int(re.search(r'fully routed nets.*?:\s*(\d+)',text('nets'))[1])]+[stats[i] for i in (0,1,4,5)]
with open('results/resource-comparison.csv','w') as f:
 w=csv.writer(f);w.writerow(['metric','H01','H02','delta','percent'])
 for m,a,b in zip('LUT FF slices DSP BRAM routed WNS TNS WHS THS'.split(),get(1),get(2)):
  w.writerow([m,a,b,round(b-a,4),round(100*(b-a)/a,3) if a else ''])

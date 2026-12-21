from pathlib import Path
import csv,json,gzip,html
R=Path('research')
def rows(file):return list(csv.DictReader(open(file)))
def table(path):
 data=list(csv.reader(open(path)))
 return '<div class="scroll"><table>'+''.join('<tr>'+''.join('<td>'+html.escape(t)+'</td>' for t in row)+'</tr>' for row in data)+'</table></div>'
states={}
for name,p in [('legacy',Path('build/old')),('full',R/'evaluation')]:
 with gzip.open(p/'phases.csv.gz','rt') as f:
  for case,t,*x in list(csv.reader(f))[1:]:
   if case in ('W01-084','W01-064','W01-090','W01-072','W01-114') and int(t) in (0,1,2,3,5,10,48,95,96):
    states.setdefault(case+' / '+t,{})[name]=list(map(int,x))
cases=rows(R/'time-to-accuracy.csv')
out='''<!doctype html><meta charset=utf-8><title>NER-04 · Coupling precision</title>
<style>body{margin:auto;max-width:1080px;font:16px system-ui;background:#f4f6f5;color:#102f3d;padding:3vw}h1{font-size:42px;letter-spacing:-1.5px}h2{margin-top:48px}small{letter-spacing:2px}section{background:white;border-radius:10px;padding:20px;margin:12px 0}select{font:inherit;padding:6px}.scroll{overflow:auto;max-height:400px}td{padding:6px 10px;border-bottom:1px solid #e7eeee;white-space:nowrap;font:13px monospace}tr:first-child{background:#deebea;position:sticky;top:0}svg{width:100%}#maps{display:grid;grid-template-columns:1fr 1fr;gap:12px}.grid{display:grid;grid-template-columns:repeat(7,1fr)}.grid span{text-align:center;font:11px monospace;padding:10px 0;overflow:hidden}b{color:#006d65}i{color:#ae5724}</style>
<small>TCFP / NER-04 &nbsp; • &nbsp; 49 SITES &nbsp; • &nbsp; 11.765 ns</small>
<h1>Where four fractional bits lose the signal</h1>
<p>Held-out quadratics · 96 updates · seeds 303060–303179. Joint final passes rose from 58 to 100 of 120. A stationary phase can still have a nonzero residual. FPGA times below are modeled.</p>
<section><select id="family"></select><p><i>● Legacy</i> &nbsp; <b>● Full + affine</b> &nbsp; Hover for paired values. Each horizontal position is one instance in manifest order.</p>
<div id="chart"></div><div id="cycles"></div></section>
<h2>Phase after a given iteration</h2>
<section><select id="caseid"></select> <select id="units"><option>raw</option><option>decoded</option></select><p>Legacy at left, full at right. Blue positive, red negative, common absolute scale per pair. Hover for exact raw values.</p><div id="maps"></div></section>
<h2>Development frontier</h2><p>Median normalized residual by state/weight fractional bits. Final-only rounding marked *. Models use legacy programs. DSP and LUT counts below are measured only for synthesized profiles.</p>
<section id="sweep"></section>
<h2>Array schedule · clocks from acceptance</h2><section>''' 
for label,n in [('SUB',8),('Affine MUL',9),('Mixed DIV',60)]:
 out+=f'<p>{label} · {11+n} clocks</p><div style="display:flex;color:white;font-size:12px">'+''.join(f'<span title="{s}" style="background:{c};padding:7px 0;text-align:center;width:{k*100/71}%">{k}</span>' for s,c,k in [('snapshot, MAC, launch','#395474',9),('local','#008274',n),('commit, check','#a75025',2)])+'</div>'
out+='''<p>Blue through local launch, green local execution, orange commit and check. Three prior launches cost 58 clocks. First-hit comparisons are observations, with no feedback into hardware.</p></section>
<script>
const D='''+json.dumps(cases)+', S='+json.dumps(states)+', P='+json.dumps(rows(R/'precision-sweep.csv'))+''';
const el=x=>document.getElementById(x);
function options(id,values,fn){for(let v of values)el(id).add(new Option(v,v));el(id).onchange=fn}
function graph(id,data,log){
 let text='<svg viewBox="0 0 1000 235">', ticks=log?[-6,-4,-2,0,2,4,6]:[0,250,500,750,1000,1250,1500];
 const y=v=>log?210-15*(v+6):210-v*.12;
 for(let n of ticks)text+='<path stroke="#dde5e5" d="M65 '+y(n)+'h925"/><text x="0" y="'+y(n)+'">'+(log?'1e':'')+n+'</text>';
 data.forEach(([name,a,b],i)=>{
 let x=75+900*(i+.5)/data.length;
 for(let [v,col,dx] of [[a,'#ae5724',-3],[b,'#006d65',3]]){
 let yy=v===''?225:y(log?Math.log10(Math.max(v,1e-6)):Math.min(v,1500));
 text+='<circle cx="'+(x+dx)+'" cy="'+yy+'" r="4" fill="'+col+'"><title>'+name+' · '+(v||'no hit')+'</title></circle>'}
 });
 el(id).innerHTML=(log?'Final normalized residual · log scale':'First joint hit · clocks, capped at 1500, misses below zero')+text+'</svg>'
}
function draw(){let a=D.filter(r=>r.family===el('family').value);graph('chart',a.map(r=>[r.id,r.oldResidual,r.newResidual]),true);graph('cycles',a.map(r=>[r.id,r.old,r.new]),false)}
options('family',[...new Set(D.filter(r=>r.id.startsWith('W01')).map(r=>r.family))],draw);draw();
function maps(){let a=S[el('caseid').value],m=Math.max(1,...Object.values(a).flat().map(Math.abs));el('maps').innerHTML=Object.values(a).map(x=>'<div class="grid">'+x.map(v=>'<span title="'+v+'" style="background:rgba('+(v<0?'221,85,50':'40,156,194')+','+.65*Math.abs(v)/m+')">'+(el('units').value==='raw'?v:(v/65536).toPrecision(4))+'</span>').join('')+'</div>').join('')}
options('caseid',Object.keys(S),maps);el('caseid').value='W01-084 / 2';el('units').onchange=maps;maps();
for(let p of P)el('sweep').innerHTML+='<p>'+p.state+'/'+p.weight+(+p.finalOnly?'*':'')+' <meter min="0" max="6" value="'+(-Math.log10(p.medianResidual))+'"></meter> '+Number(p.medianResidual).toPrecision(4)+' · '+p.success+'/60</p>';
</script><p>Bars show −log10 residual, longer is better.</p>'''
for title,file in [('Physical costs by stage','qualification/utilization-comparison.csv'),('Timing margins in ns','qualification/timing-comparison.csv'),('Measured CPU · full','qualification/wide.csv'),('Measured RTX 3070 · full','qualification/full.csv'),('Paired outcomes including stress','research/time-to-accuracy.csv'),('Stationarity, clips and periods','research/heldout-results.csv'),('Mappings and rejections','research/evaluation/mapping-ledger.csv')]:
 out+='<h2>'+title+'</h2>'+table(file)
(R/'interactive-report.html').write_text(out)
u=rows('qualification/utilization-comparison.csv')
t=rows('qualification/timing-comparison.csv')
bars='<h2>Synthesized tradeoffs</h2><section>'
for profile,key in [('P0','NER-02'),('P2','p2'),('P1','final')]:
 cost={r['resource']:r['used'] for r in u if r['origin']==key and r['stage']=='synthesis'}
 dev=next(r for r in rows('research/pareto-candidates.csv') if r['profile']==profile)
 bars+=f'<p>{profile} · {cost["DSPs"]} DSP · {cost["Slice LUTs"]} LUT · median {dev["dev_residual_median_original_program"]} <meter min="113500" max="114100" value="{cost["Slice LUTs"]}"></meter></p>'
bars+='<p>Synthesis LUT axis 113500–114100. All three are nondominated by this cost and modeled median. Only P0 and P1 have route evidence.</p></section><h2>Routed margins</h2><section>'
for r in t:
 if r['stage']=='routed':
  for col in ['WNS_ns','WHS_ns']:
   bars+=f'<p>{r["origin"]} {col} <meter min="0" max=".1" value="{r[col]}"></meter> {r[col]} ns</p>'
bars+='</section>'
(R/'interactive-report.html').write_text(out.replace('<h2>Physical costs',bars+'<h2>Physical costs'))

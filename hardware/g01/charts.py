"""Native SVG, with each panel sourced from the checked machine-readable tables."""
from pathlib import Path
import csv,sys,html,math
from graph import offsets
from oracle import search,adj
from streams import write
ink='#14334a';muted='#496371';teal='#00756b';blue='#365fa0';gold='#b8571a';grid='#dce6eb'
shapes=['S4','H6','S8','H8']
algs=['event','early']
def rows(name):return list(csv.DictReader(open(root/name)))
def start(title,subtitle,height):
    global svg
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{height}" viewBox="0 0 1120 {height}"><title>{title}</title>',
         '<rect width="100%" height="100%" fill="white"/>']
    text(36,44,title,26,ink,'start',700)
    text(36,74,subtitle,16,muted)
def text(x,y,s,size=16,color=ink,anchor='start',weight=400):
    svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}" fill="{color}">{html.escape(str(s))}</text>')
def line(x,y,u,v,color=grid,w=1):
    svg.append(f'<path d="M{x} {y} L{u} {v}" stroke="{color}" stroke-width="{w}"/>')
def rect(x,y,w,h,color):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')
def dot(x,y,r,color):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')
def save(name):
    (root/name).write_text('\n'.join(svg+['</svg>'])+'\n')
def geometry():
    metrics={r['id']:r for r in rows('metrics.csv') if r['mode'] in ['available','weighted']}
    start('One source on a periodic 7 × 7 array','Mathematical distances in logical rounds. Port numbers refer to the sender. No placement is implied.',755)
    for j,k in enumerate(shapes):
        cx=165+j*263
        text(cx,120,k,21,ink,'middle',700)
        for i,(dx,dy) in enumerate(offsets[k]):
            x=cx+45*(dx+(.5*dy if k[0]=='H' else 0));y=193+dy*43
            color=[teal,blue,gold][0 if i<4 else 1 if dx!=dy else 2]
            line(cx,193,x,y,color,2);dot(x,y,13,color);text(x,y+5,i,14,'white','middle',700)
        dot(cx,193,8,ink)
        d=search(adj(7,k,'N',1),[24])
        for v,c in d.items():
            y,x=divmod(v,7);x=cx+(x-3)*29;y=295+y*29
            rect(x-14,y-14,28,28,[ink,teal,'#4c988d','#9ac9bf','#cce5df','#e1efeb','#f0f6f4'][c])
            text(x,y+5,c,14,'white' if c<3 else ink,'middle')
        r=metrics['N'+k+'_7_periodic']
        text(cx,511,f'{r["arcs"]} arcs  ·  mean {float(r["mean"]):.2f}',15,ink,'middle')
    line(36,530,1084,530)
    text(36,561,'Mean sites in ball',17,ink,'start',700)
    for j in range(7):text(355+110*j,561,f'r = {j}',15,muted,'middle')
    for i,k in enumerate(shapes+['HIER']):
        y=591+26*i
        text(36,y,k if i<4 else 'HIER · weighted clocks',15)
        r=metrics[('N'+k if i<4 else k)+'_7_periodic']
        values=list(map(float,r['mean_ball'].split()))
        for j in range(7):
            x=355+110*j;a=values[min(j,len(values)-1)]
            rect(x-46,y-17,92*a/49,22,'#ddf1ec')
            text(x,y,f'{a:.2f}' if a%1 else int(a),15,ink,'middle')
    text(36,732,'Center included. Opposite edges wrap independently. H8 and S8 differ only in port numbering on these coordinates.',15,muted)
    save('geometry.svg')
def panels(name,title,sub,items,foot):
    start(title,sub,712)
    for j,(heading,values,fmt) in enumerate(items):
        x=36+j%2*540;y=125+j//2*272
        text(x,y,heading,18,ink,'start',700)
        limit=max(map(max,values))
        for i,(a,b) in enumerate(values):
            yy=y+38+i*49
            text(x,yy+7,shapes[i],16,ink,'start',700)
            for q,v in enumerate([a,b]):
                end=330*v/limit
                rect(x+49,yy-12+q*19,end,14,[teal,blue][q])
                text(x+56+end,yy+q*19,format(v,fmt),14)
        line(x,y+231,x+490,y+231)
    text(36,663,'Upper bar    Event',15,teal,'start',700)
    text(246,663,'Lower bar    Early stop',15,blue,'start',700)
    text(36,691,foot,14,muted)
    save(name+'.svg')
def costs():
    p={(r['profile'][1:3],r['alg'],r['job']):r for r in rows('pools.csv') if r['profile'][0]=='N' and r['profile'][-1]=='7'}
    def values(fn):return [[fn(s,a) for a in algs] for s in shapes]
    def col(job,k,m=1):return values(lambda s,a:float(p[s,a,job][k])*m)
    route={r['build']:r for r in rows('routes.csv')}
    reg={r['build']:r for r in rows('paths.csv') if r['report']=='reg_max' and r['index']=='0'}
    def field(t,k):return values(lambda s,a:float(t[a+'N'+s+'7'][k]))
    panels('timing','Mapped area and complete service','Native 7 × 7 profiles  /  Artix-7 A200T OOC  /  elapsed time projected at the closed 11.765 ns period',
           [('Routed slice LUTs',field(route,'LUT'),',.0f'),('Worst register path · data delay (ns)',field(reg,'delay_ns'),'.3f'),
            ('Loss · 99 replies (µs)',col('loss','service',.011765),'.3f'),('All · 1,089 replies (µs)',col('pooled','service',.011765),'.2f')],
           'All times include initialization and drain. The pooled eight-port answers differ from native S4 in 13 frames.')
    panels('activity','Selective evaluation and publication cost','RTL counters  /  native 7 × 7 profiles  /  three loss histories  /  99 replies including initialization',
           [('Tile evaluations',col('loss','eval'),',.0f'),('Enabled metadata sites',col('loss','metadata'),',.0f'),
            ('Directed publication incidences',col('loss','edges'),',.0f'),('Application write enables',col('loss','writes'),',.0f')],
           'Incidences count potential fanout before coalescing. Early stop uses a global test. These counts do not measure switching.')
    panels('regimes','Where shorter paths matter','RTL service clocks  /  native 7 × 7 profiles  /  three held-out histories per panel  /  every response consumed',
           [(name,col(k,'service'),',.0f') for name,k in [('Terminal singleton','leaf'),('Dense alternating','all'),('Alternate root survives','alternate'),('Last source removed','loss')]],
           'The upper row uses ranked masks. The lower row uses the connected cyclic graph and global invalidation on deletion.')
def power():
    r={(x['candidate'],x['job']):x for x in rows('pairs.csv') if x['axis']=='engine' and x['kind']=='net' and x['candidate'].endswith('7')}
    def values(k,job='loss'):
        return [[float(r['eventN'+s+'7',job][prefix+k]) for prefix in ('','ref_')] for s in shapes]
    panels('energy','Race to completion on the common cyclic task','Modeled on-chip energy  /  routed functional SAIF  /  25 °C junction  /  native 7 × 7  /  loss, 99 replies',
           [('Total (nJ per reply)',values('total_per'),'.3f'),('Dynamic (nJ per reply)',values('dyn_per'),'.3f'),
            ('Static (nJ per reply)',values('static_per'),'.3f'),('Clock (nJ per reply)',[[v/99 for v in a] for a in values('clock_nJ')],'.3f')],
           'Clock energy is part of dynamic energy. Static accrues throughout each own-duration window. No board measurement.')
    panels('power','Clock and logic contributions','Modeled on-chip power  /  routed functional SAIF  /  25 °C junction  /  native 7 × 7  /  loss, time weighted',
           [(label,values(k),' .3f') for label,k in [('Dynamic (mW)','dyn_mW'),('Clock (mW)','clock_mW'),('Logic (mW)','logic_mW'),('Signals (mW)','signal_mW')]],
           'The lower power of a longer run need not reduce energy per result. The clock continues between updates.')
def pareto():
    data=[r for r in rows('efficiency.csv') if r['job']=='loss' and r['build'].endswith('7') and r['build'][-4]=='N']
    start('Area, elapsed time and modeled energy','Native 7 × 7 cyclic loss  /  99 replies  /  routed OOC at 11.765 ns  /  functional SAIF, typical 25 °C',636)
    px=lambda x:105+(x-500)*1.65
    py=lambda y:525-(y-7)*108
    for tick in range(7,12):
        y=py(tick)
        line(105,y,735,y);text(90,y+5,tick,14,muted,'end')
    for tick in range(500,901,50):
        x=px(tick)
        line(x,115,x,525);text(x,550,tick,14,muted,'middle')
    text(412,578,'Routed slice LUTs',15,ink,'middle')
    text(43,108,'µs',15)
    text(811,123,'Build',15,ink,'start',700);text(1074,123,'nJ / reply',15,ink,'end',700)
    frontier=[r for r in data if not r['dominated_by']]
    for a,b in zip(sorted(frontier,key=lambda r:int(r['LUT'])),sorted(frontier,key=lambda r:int(r['LUT']))[1:]):
        line(px(int(a['LUT'])),py(float(a['ns'])/1000),px(int(b['LUT'])),py(float(b['ns'])/1000),gold,2)
    for i,r in enumerate(sorted(data,key=lambda r:(r['build'][:-4],r['LUT']))):
        name=r['build'];color=teal if name.startswith('event') else blue
        x,y=px(int(r['LUT'])),py(float(r['ns'])/1000)
        # Neighboring points can share a clock count. Use offset labels.
        dx,dy=(0,-14)
        if name[-2]=='8':dx,dy=(-20,-16) if (name[-3]=='S')==name.startswith('early') else (20,26)
        if not r['dominated_by']:dot(x,y,10,gold)
        dot(x,y,7,color)
        text(x+dx,y+dy,name[-3:-1],14,color,'middle',700)
        text(811,162+43*i,name[:-4]+' '+name[-3:-1],16,color)
        text(1074,162+43*i,f"{float(r['nJ_reply']):.3f}",16,ink,'end')
    text(36,612,'Orange marks nondominated builds across LUT, FF, elapsed time and energy. Coincident early-stop points differ by 3 LUTs.',14,muted)
    save('pareto.svg')
def pace():
    slow={r['tag'][:-3]:r for r in rows('pace.csv')}
    fast={r['build']:r for r in rows('efficiency.csv') if r['job']=='loss'}
    def vals(table,field,denom=1):
        return [[float(table[a+'N'+s+'7'][field])/denom for a in algs] for s in shapes]
    panels('horizon','Same replies, different arrival schedules',
        'Modeled on-chip energy  /  7 × 7 native cyclic loss  /  99 replies  /  functional SAIF, 25 °C  /  nJ per reply',
        [('W1 · immediate service, total',vals(fast,'nJ_reply'),'.3f'),
         ('W2 · 20-clock slots, total',vals(slow,'total_per'),'.3f'),
         ('W1 · dynamic',vals(fast,'dyn_nJ',99),'.3f'),
         ('W2 · dynamic',vals(slow,'dyn_per'),'.3f')],
        'Each panel starts at zero with its own scale. The paced check is supplementary. It uses its own 1,980-clock traces.')
if __name__=='__main__':
    root=Path(sys.argv[1]);geometry();costs()
    if (root/'pairs.csv').exists():power();pareto()
    if (root/'pace.csv').exists():pace()

"""One nonoverlapping pass over XPE LOGIC entries. Leave clock and static global."""
import csv,sys,xml.etree.ElementTree as ET
from pathlib import Path
from streams import write

def split(b,t,out):
    rows=[]
    for r in csv.DictReader(open(t/'windows.csv')):
        tag=r['tag'];key=r['window']
        root=ET.parse(b/'power'/tag/(key+'.xpe'))
        volts={e.get('name'):float(e.get('voltage')) for e in root.iter('SOURCE')}
        assert volts==dict(Vccbram=1.,Vccint=1.,Vccaux=1.8,Vccadc=1.8)
        clk,=root.iter('CLOCK')
        assert clk.get('name')=='clk' and abs(float(clk.get('power'))*1000-float(r['clock_mW']))<1e-7
        rec=dict(tag=tag,window=key,hash=r['hash'],ns=r['ns'],clock_mW=r['clock_mW'],static_mW=r['static_mW'])
        visited=set()
        for part in ['engine','top']:
            for group in ['logic','ff','high']:
                for term in ['cell','signal']:rec[part+'_'+group+'_'+term]=0.
        for entry in root.iter('LOGIC'):
            part={'g01_live/engine':'engine','g01_live':'top'}[entry.get('hierName')]
            tagname=entry.get('name')
            assert tagname in ('sys','High_Fanout_Nets')
            clock=entry.get('clock')
            group='high' if tagname=='High_Fanout_Nets' else {'clk':'ff','Unclocked_or_HFN_instance':'logic'}[clock]
            assert (part,group) not in visited
            visited.add((part,group))
            rec[part+'_'+group+'_cell']=round(1000*float(entry.get('power')),6)
            rec[part+'_'+group+'_signal']=round(1000*float(entry.get('sp')),6)
        assert len(visited)==(4 if '2' in tag else 6)
        for suffix,field in [('_cell','logic_mW'),('_signal','signal_mW')]:
            assert abs(sum(v for k,v in rec.items() if k.endswith(suffix))-float(r[field]))<1e-6
        for prefix in ['engine','top']:
            rec[prefix+'_mW']=round(sum(v for k,v in rec.items() if k.startswith(prefix+'_')),6)
        rec['residual_mW']=round(float(r['dyn_mW'])-float(r['clock_mW'])-rec['engine_mW']-rec['top_mW'],6)
        assert abs(rec['residual_mW'])<.012
        rows.append(rec)
    write(out/'parts.csv',rows)
if __name__=='__main__':split(*map(Path,sys.argv[1:]))

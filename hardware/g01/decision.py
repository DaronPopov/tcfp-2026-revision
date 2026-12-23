"""Explicit paired screens. Functional W1 totals never mix with overlapping variants."""
from pathlib import Path
from collections import defaultdict
import csv,sys,statistics as st,math
from streams import write
def table(path):
    with open(path) as f:return list(csv.DictReader(f))
def report(d):
    routes={r['build']:r for r in table(d/'routes.csv')}
    pools={(r['alg']+r['profile'],r['job']):r for r in table(d/'pools.csv')}
    pairs={(r['candidate'],r['axis'],r['kind'],r['job']):r for r in table(d/'pairs.csv')}
    costs=table(d/'costs.csv')
    cpu=table(d/'cpu.csv')
    windows={(r['tag'],r['window']):r for r in table(d/'windows.csv')}
    horizons=[]
    for (tag,name),r in windows.items():
        if name in ['default','ambient','leaf311_idle'] or name.startswith('hot'):continue
        base=windows[tag,'leaf311_idle']
        assert base['results']=='0' and int(base['cycles'])==200
        idle=float(base['total_mW'])
        length=float(r['ns'])
        excess=float(r['total_nJ'])-idle*length/1000
        horizons.append(dict(tag=tag,hash=r['hash'],window=name,ns=length,replies=r['results'],
              idle_mW=idle,actual_nJ=r['total_nJ'],above_idle_nJ=round(excess,8),
              above_idle_per=round(excess/int(r['results']),8)))
    write(d/'horizon.csv',horizons)
    records=[];screens=[]
    for build,r in routes.items():
        alg,key=build[:-4],build[-4:]
        n=int(key[-1]);period=float(r['period'])
        event='event'+key
        assert r['status']=='MET'
        for job in ('pooled','loss','leaf','all','alternate','stable','ring','root','cluster','one','two','row'):
            pool=pools[build,job]
            match=pairs[event,'engine','net',job]
            assert pool['hash']==match['hash']==r['hash']
            prefix='ref_' if alg=='early' else ''
            assert float(pool['service'])==float(match[prefix+'cycles'])
            assert pool['responses']==match[prefix+'results']
            count=int(pool['responses']);ns=int(pool['service'])*period
            assert abs(ns-float(match[prefix+'ns']))<1e-5
            total=float(match[prefix+'total_nJ']);dyn=float(match[prefix+'dyn_nJ'])
            f=1000*count/ns
            base=alg+key[0]+'S4'+key[-1]
            record=dict(build=build,hash=r['hash'],job=job,responses=count,changed_maps=pool['different_maps'],
                        LUT=r['LUT'],FF=r['FF'],clocks=pool['service'],ns=round(ns,3),Mreply_s=round(f,6),
                        Kreply_s_LUT=round(f*1000/int(r['LUT']),6),dyn_nJ=dyn,total_nJ=total,
                        nJ_reply=round(total/count,8),Mreply_J=round(1000*count/total,6),
                        eval=pool['eval'],metadata=pool['metadata'],writes=pool['writes'],edges=pool['edges'])
            records.append(record)
            if n!=7 or job not in ('pooled','loss'):continue
            for axis in ['geometry','engine']:
                if axis=='geometry' and base==build:continue
                if axis=='engine' and alg!='event':continue
                v=pairs[build,axis,'net',job]
                assert int(v['histories'])==(33 if job=='pooled' else 3)
                timed=pairs[build,axis,'timed',job]
                hot=pairs.get((build,axis,'net','hotloss')) if job=='loss' else None
                ratios=[float(row['adverse_ratio']) for row in [v,timed]+([hot] if hot else [])]
                screens.append(dict(candidate=build,hash=r['hash'],axis=axis,reference=v['reference'],ref_hash=v['ref_hash'],job=job,
                      changed_histories=v['changed_outputs'],time_ratio=v['time_ratio'],energy_ratio=v['total_ratio'],
                      dyn_ratio=v['dyn_ratio'],break_even=v['break_even_power'],adverse=ratios[0],
                      timed_ratio=timed['total_ratio'],timed_adverse=ratios[1],hot_ratio=hot['total_ratio'] if hot else '',
                      hot_adverse=ratios[2] if hot else '',latency20=int(float(v['time_ratio'])<=.8),
                      energy10=int(max(ratios)<=.9),faster=int(float(v['time_ratio'])<1)))
    for r in records:
        def dominates(x):
            if x['build'][-1]!=r['build'][-1] or x['build'][-4]!=r['build'][-4] or x['job']!=r['job']:return False
            if r['job'] not in ('loss','alternate','ring') and (x['build'][-2]=='8')!=(r['build'][-2]=='8'):return False
            diff=[float(x[k])-float(r[k]) for k in ['LUT','FF','ns','total_nJ']]
            return max(diff)<=0 and min(diff)<0
        r['dominated_by']=' '.join(x['build'] for x in records if dominates(x))
    write(d/'efficiency.csv',records);write(d/'screens.csv',screens)
    rows=[]
    for build,rt in routes.items():
        a,k=build[:-4],build[-4:]
        jobs=[r for r in costs if r['profile']==k and r['alg']==a]
        for cold in '01':
            data=[r for r in cpu if r['profile']==k and r['cold']==cold]
            method=min('01',key=lambda m:sum(float(r['median']) for r in data if r['seed']=='303' and r['method']==m))
            median={(r['seed'],r['case']):float(r['median']) for r in data if r['method']==method}
            ratios=[];best=[]
            for job in jobs:
                t=int(job['service'])*float(rt['period'])
                ratios.append(t/median[job['seed'],job['case']])
                best.append(t/float(job['cold_ns' if int(cold) else 'hot_ns']))
            assert len(ratios)==33
            rows.append(dict(build=build,hash=rt['hash'],cold=cold,selected=method,selected_min=min(ratios),selected_median=st.median(ratios),
                             best_min=min(best),best_median=st.median(best),best_max=max(best)))
    write(d/'native.csv',rows)
if __name__=='__main__':report(Path(sys.argv[1]))

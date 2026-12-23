"""Independent decimal check of the prospective screens, from individual W1 reports."""
import csv,sys
from decimal import Decimal as D
from pathlib import Path

def rows(d,f):
    return list(csv.DictReader(open(d/(f+'.csv'))))

def check(d):
    w=rows(d,'windows')
    routes={r['build']:r for r in rows(d,'routes')}
    cases='stable one two row all cluster leaf root alternate loss ring'.split()
    seeds=['311','313','317']
    def total(name,subset):
        a=[r for r in w if r['tag']==name and r['window'] in subset]
        assert sorted(x['window'] for x in a)==sorted(subset)
        duration=energy=dyn=D(0)
        history={}
        for x in a:
            assert x['results']=='33' and x['ps']=='11765'
            assert x['matched'].startswith('100%')
            assert x['confidence']=='High'
            assert x['other']=='0' and x['junction_C']==('60.0' if x['window'].startswith('hot') else '25.0')
            t=D(x['cycles'])*D('11.765')
            duration+=t
            energy+=t*D(x['total_mW'])/1000
            dyn+=t*D(x['dyn_mW'])/1000
            history[x['window']]=(x['input'],x['output'])
        return duration,energy,dyn,history
    def near(x,y):assert abs(D(x)-y)<D('0.0000001'),(x,y)
    tests=rows(d,'screens')
    assert len(tests)==22
    for r in tests:
        a,b=r['candidate'],r['reference']
        assert a.endswith('7') and b.endswith('7')
        assert routes[a]['hash']==r['hash'] and routes[b]['hash']==r['ref_hash']
        assert routes[a]['status']==routes[b]['status']=='MET'
        assert b==('early'+a[-4:] if r['axis']=='engine' else a[:-3]+'S47')
        pool=r['job']=='pooled'
        ratios=[]
        for category in ['main','timed']+([] if pool else ['hot']):
            kind='timed' if category=='timed' else 'net'
            names=[c+s+'_run' for s in seeds for c in cases if pool or c=='loss']
            if category=='timed' and pool:
                names=[s for s in names if s.startswith(('leaf','loss','stable311','all311'))]
                assert len(names)==8
            if category=='hot':names=['hot'+s for s in names]
            t,e,q,x=total(a+kind,names)
            u,f,p,y=total(b+kind,names)
            assert all(x[k][0]==y[k][0] for k in names)
            diff=sum(x[k][1]!=y[k][1] for k in names)
            if not pool or r['axis']=='engine':assert diff==0
            adverse=(e+q/20)/(f-p/20)
            if category=='main':
                assert int(r['changed_histories'])==diff
                near(r['time_ratio'],t/u)
                near(r['break_even'],u/t)
                near(r['energy_ratio'],e/f)
                near(r['adverse'],adverse)
                near(r['dyn_ratio'],q/p)
                assert int(r['latency20'])==int(5*t<=4*u)
                assert int(r['faster'])==int(t<u)
            else:
                near(r[category+'_ratio'],e/f)
                near(r[category+'_adverse'],adverse)
            ratios.append(adverse)
        assert int(r['energy10'])==int(10*max(ratios)<=9)
    event=[x for x in tests if x['axis']=='geometry' and x['candidate'].startswith('event')]
    assert len(event)==6 and not any(int(x['latency20']) for x in event)
    assert {(x['candidate'],x['job']) for x in event if x['energy10']=='1'}=={('eventNS87','loss'),('eventNH87','loss')}
    assert not any(int(x['faster']) or int(x['energy10']) for x in tests if x['axis']=='engine')
    print('PASS 22 screens with independently grouped Decimal durations, energy and sensitivities')
if __name__=='__main__':check(Path(sys.argv[1]))

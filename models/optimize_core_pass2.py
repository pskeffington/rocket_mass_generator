"""L10-CORE-R: tank-free passive parameter sensitivity, not hardware sizing."""
import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product
from pathlib import Path
import optimize_l10 as s

BASE=s.Config(design='core',masonry_capacity=1.,masonry_g=37.5,split=True,interzone=200.,ua=0.,buffer_capacity=0.)

def run(job):
    n,rs,ratio,scale,dt=job
    c=replace(BASE,modules=n,source_R=rs,ratio=ratio,emitter_scale=scale)
    try:
        return s.simulate(c,dt)
    except (ValueError,AssertionError,RuntimeError) as exc:
        return dict(modules=n,source_R=rs,ratio=ratio,emitter_scale=scale,dt=dt,error=repr(exc))

def key(r):
    return tuple(r[k] for k in ('modules','source_R','ratio','emitter_scale'))

def dominates(a,b):
    x=(a['dc_Wh'],-a['backup_kWh'],-a['overheat_degree_h'])
    y=(b['dc_Wh'],-b['backup_kWh'],-b['overheat_degree_h'])
    return all(i>=j for i,j in zip(x,y)) and any(i>j for i,j in zip(x,y))

def main():
    jobs=[(0,.06,1.2,1.,120)]
    jobs += [(n,r,1.2,1.,120) for n,r in product((8,12,16,20),(.03,.06,.12))]
    jobs += [(16,.06,m,1.,120) for m in (.8,1.6)]
    jobs += [(16,.06,1.2,e,120) for e in (.5,1.5)]
    jobs += [(16,.03,1.2,1.5,120),(20,.03,1.2,1.5,120)]
    with ProcessPoolExecutor(max_workers=6) as pool: results=list(pool.map(run,jobs))
    rows=[r for r in results if 'error' not in r]; bad=[r for r in results if 'error' in r]
    assert len(rows)+len(bad)==len(jobs) and len({key(r) for r in results})==len(jobs)
    base=next(r for r in rows if not r['modules'])
    good=[r for r in rows if r['screen_pass'] and r['modules']]
    for r in rows:
        assert r['dhw_kWh']==0 and abs(r['fuel_kWh']-base['fuel_kWh'])<1e-8
        r['space_displaced_kWh']=base['backup_kWh']-r['backup_kWh']
        r['season_value_USD']=180*(r['space_displaced_kWh']*5.11/(138500*.85/3412.141633)+r['dc_Wh']*.352/1000)
        r['pareto']=r in good and not any(dominates(x,r) for x in good)
    for n,dc,rad in [(8,52.22356,3.24950),(12,51.37550,3.90508),(16,48.43189,4.34711),(20,45.08853,4.66584)]:
        r=next(r for r in rows if key(r)==(n,.06,1.2,1.))
        assert abs(r['dc_Wh']-dc)<1e-4 and abs(r['rad_kWh']-rad)<1e-4
    for name,items in [('core_pass2_results.csv',rows),('core_pass2_rejected.csv',bad)]:
        with Path(__file__).with_name(name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(items[0]) if items else ['error']);w.writeheader();w.writerows(items)
    print('attempted',len(jobs),'solved',len(rows),'screen',sum(r['screen_pass'] for r in rows),'pareto',sum(r['pareto'] for r in rows),'residual',max(r['energy_residual_W'] for r in rows),'drift',max(r['cycle_drift_K'] for r in rows),flush=True)
    for r in rows:print(key(r),*[round(r[k],6) for k in ('dc_Wh','rad_kWh','space_displaced_kWh','backup_kWh','overheat_degree_h','peak_input_W','season_value_USD')],r['screen_pass'],r['pareto'],flush=True)
    picks={key(r) for r in (max(good,key=lambda r:r['dc_Wh']),max(good,key=lambda r:r['space_displaced_kWh']),max(good,key=lambda r:r['season_value_USD']),next(r for r in rows if key(r)==(16,.06,1.2,1.)))}
    with ProcessPoolExecutor(max_workers=4) as pool: fine=list(pool.map(run,[(*k,60) for k in sorted(picks)]))
    for r in fine:
        old=next(x for x in rows if key(x)==key(r))
        err={k:abs(r[k]-old[k])/max(abs(r[k]),1e-8) for k in ('dc_Wh','rad_kWh','backup_kWh')}
        print('refine',key(r),err,flush=True);assert max(err.values())<.02
if __name__=='__main__':main()

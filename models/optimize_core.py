"""Tank-free CHP sensitivity screen. Pump points are hypothetical, not specifications."""
import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product
from pathlib import Path
import optimize_l10 as s
import optimize_pump as p

MODES={'passive':(0.,0.),'low':(.5,1.),'full':(1.,5.)}
BASE=s.Config(design='core',masonry_capacity=1.,masonry_g=37.5,split=True,interzone=200.,ua=0.,buffer_capacity=0.)

def run(job):
    n,emitter,mode,dt=job
    speed,power=MODES[mode]
    c=replace(BASE,modules=n,emitter=emitter,emitter_capacity=.09 if emitter=='cast_iron' else .03)
    p.HEAD=s.t.RHO*9.81*1.6*speed**2;p.FREE=8.4*speed;p.WATTS=power
    def assist(tb,tw,c,fuel,draw):
        if speed and n and fuel>0 and tb>tw:
            return p.assisted(tb,tw,c),power
        return s.collector(tb,tw,c),0.
    m,trace=s.simulate(c,dt,assist=assist,trace=True)
    return dict(m,mode=mode,speed_fraction=speed,pump_assumed_W=power,**p.dispatch(trace,dt,24.))

def main():
    jobs=[(0,'cast_iron','passive',120)]+[(n,e,m,120) for n,e,m in product((8,12,16,20),('cast_iron',),MODES)]+[(n,'baseboard',m,120) for n,m in product((12,16),('passive','low'))]
    with ProcessPoolExecutor(max_workers=4) as pool: rows=list(pool.map(run,jobs))
    base=rows[0]['backup_kWh']
    for r in rows:
        r['space_displaced_kWh']=base-r['backup_kWh'];r['season_value_USD']=180*(r['space_displaced_kWh']*5.11/(138500*.85/3412.141633)+r['net_Wh']*.352/1000)
    good=[r for r in rows if r['screen_pass'] and r['modules']]
    def dom(a,b):
        x=(a['net_Wh'],-a['backup_kWh'],-a['overheat_degree_h']);y=(b['net_Wh'],-b['backup_kWh'],-b['overheat_degree_h'])
        return all(i>=j for i,j in zip(x,y)) and any(i>j for i,j in zip(x,y))
    for r in rows:r['pareto']=r in good and not any(dom(x,r) for x in good)
    out=Path(__file__).with_name('core_results.csv')
    with out.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for r in rows:print(r['modules'],r['emitter'],r['mode'],*[round(r[k],5) for k in ('net_Wh','pump_Wh','rad_kWh','backup_kWh','space_displaced_kWh','overheat_degree_h','peak_basement_C','season_value_USD')],r['pareto'],flush=True)
    print('residual',max(r['energy_residual_W'] for r in rows),'drift',max(r['cycle_drift_K'] for r in rows),'screen',sum(r['screen_pass'] for r in rows),flush=True)
    picks=[max(good,key=lambda r:r['net_Wh']),max(good,key=lambda r:r['season_value_USD']),min(good,key=lambda r:r['backup_kWh'])]
    jobs=list({(r['modules'],r['emitter'],r['mode'],60) for r in picks})
    with ProcessPoolExecutor(max_workers=4) as pool: fine=list(pool.map(run,jobs))
    for r in fine:
        old=next(x for x in rows if all(x[k]==r[k] for k in ('modules','emitter','mode')))
        err={k:abs(r[k]-old[k])/max(abs(r[k]),1e-8) for k in ('dc_Wh','rad_kWh','backup_kWh','net_Wh')};print('refine',r['modules'],r['emitter'],r['mode'],err,flush=True);assert max(err.values())<.02
    assert len(rows)==17 and all(r['dhw_kWh']==0 for r in rows)
if __name__=='__main__':main()

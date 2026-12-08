"""L08 effective thermal storage sensitivity, not construction guidance."""
import csv
from itertools import product
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import rocket_chp_transient as t
from optimize_l07 import PROFILES, DESIGNS

KEYS = ('capacity_kWh_K','conductance_W_K','profile','design')
METRICS = ('dc_kWh','rad_kWh','backup_kWh','masonry_release_kWh')


def run(case, dt=120):
    c,g,p,d=case
    n,rs,bank,ratio=DESIGNS[d]
    spans=PROFILES[p]
    power=t.FUEL_DAY*1000/sum(b-a for a,b in spans)
    def heat(hour):
        return power if any(a<=hour<b for a,b in spans) else 0.
    old=t.CAP.copy(),t.GM,t.AREA,t.RATIO
    try:
        t.CAP[1]=c*3.6e6
        t.CAP[2]=old[0][2]*bank/2
        t.GM,t.AREA,t.RATIO=g,3.25*bank,ratio
        m,rows=t.simulate(n,rs,0.,dt=dt,warm_days=20,profile=heat)
    finally:
        t.CAP[:],t.GM,t.AREA,t.RATIO=old
    assert abs(m['fuel_kWh']/t.FUEL_DAY-1)<.001
    tm=np.array([r['masonry_C'] for r in rows])
    tb=np.array([r['basement_C'] for r in rows])
    q=g*(tm-tb)*dt/3.6e6
    off=np.array([r['fuel_W']==0 for r in rows])
    m.update(zip(KEYS,case))
    m.update(tau_hours=1000*c/g,mean_masonry_C=float(tm.mean()),masonry_swing_K=float(np.ptp(tm)),mean_basement_C=float(tb.mean()),basement_swing_K=float(np.ptp(tb)),basement_degree_hours=float(np.maximum(tb-24,0).sum()*dt/3600),masonry_release_kWh=float(q.sum()),post_input_release_fraction=float(q[off].sum()/q.sum()),peak_input_W=max(r['heat_in_TEG_W'] for r in rows))
    assert abs(m['masonry_release_kWh']-.8*t.EFF*t.FUEL_DAY)<.02*c
    m['screen_pass']=m['peak_input_W']<=1000 and m['peak_supply_C']<=80
    return m


def main():
    cases=list(product((.25,.5,1.),(37.5,75.,150.),('reference','split'),('heater','heating')))
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(run,cases))
    index={tuple(r[k] for k in KEYS):r for r in rows}
    ref=index[(.5,75.,'reference','heater')]
    for r in rows:
        c,g,p,d=(r[k] for k in KEYS)
        r['extra_displaced_kWh']=index[(c,g,p,'heater')]['backup_kWh']-r['backup_kWh']
        r['displaced_vs_reference_heater_kWh']=ref['backup_kWh']-r['backup_kWh']
        r['savings_vs_reference_heater_USD']=180*(r['displaced_vs_reference_heater_kWh']*5.11/(138500*.85/3412.141633)+r['dc_kWh']*.352)
    good=[r for r in rows if r['screen_pass'] and r['design']=='heating']
    winners=[max(good,key=lambda r:r['dc_kWh']),max(good,key=lambda r:r['savings_vs_reference_heater_USD']),min(good,key=lambda r:r['peak_basement_C']),min(good,key=lambda r:r['basement_degree_hours'])]
    checks={tuple(r[k] for k in KEYS) for r in winners}|{(.5,75.,'reference','heating'),(.5,75.,'split','heating')}
    for case in sorted(checks):
        fine=run(case,60)
        errs={k:abs(fine[k]-index[case][k])/max(abs(fine[k]),1e-9) for k in METRICS}
        print('refinement',case,errs,flush=True)
        assert max(errs.values())<.02
    path=Path(__file__).parent/'results'/'l07_results.csv'
    if not path.exists(): path=Path(__file__).with_name('l07_results.csv')
    with path.open(newline='') as f: previous=list(csv.DictReader(f))
    for r in rows:
        if (r['capacity_kWh_K'],r['conductance_W_K'])==(.5,75.):
            a=next(s for s in previous if s['profile']==r['profile'] and s['design']==r['design'])
            for k in ('dc_kWh','rad_kWh','backup_kWh','peak_basement_C','mean_basement_C'):
                assert abs(float(a[k])-r[k])<=max(1e-6,.002*abs(float(a[k])))
    out=Path(__file__).with_name('l08_results.csv')
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('accepted',sum(r['screen_pass'] for r in rows),'of',len(rows))
    print('max residual',max(r['energy_residual_W'] for r in rows),'max drift',max(r['cycle_drift_K'] for r in rows))
    for r in winners:
        print('winner',{k:r[k] for k in (*KEYS,'dc_kWh','rad_kWh','peak_basement_C','mean_basement_C','basement_degree_hours','peak_masonry_C','masonry_swing_K','post_input_release_fraction','extra_displaced_kWh','savings_vs_reference_heater_USD')})

if __name__=='__main__': main()

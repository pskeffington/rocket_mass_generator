"""Equal-energy hypothetical heat-source profiles; not firing instructions."""
import csv
import hashlib
from pathlib import Path
import numpy as np
import rocket_chp_transient as t

PROFILES = {'reference': ((6,12),), 'short': ((6,10),),
            'extended': ((6,15),), 'split': ((6,9),(15,18)),
            'distributed': ((0,24),)}
DESIGNS = {'heater': (0,.14,2,1.), 'electric': (8,.06,4,1.),
           'heating': (20,.06,4,1.)}


def run(profile, design, dt=120):
    spans = PROFILES[profile]
    n, rs, bank, ratio = DESIGNS[design]
    power = t.FUEL_DAY*1000/sum(b-a for a,b in spans)
    def heat(hour):
        return power if any(a<=hour<b for a,b in spans) else 0.
    old = t.AREA, t.RATIO, t.CAP[2]
    try:
        t.AREA, t.RATIO, t.CAP[2] = 3.25*bank, ratio, old[2]*bank/2
        m, rows = t.simulate(n,rs,0.,dt=dt,profile=heat)
    finally:
        t.AREA,t.RATIO,t.CAP[2] = old
    assert abs(m['fuel_kWh']/t.FUEL_DAY-1)<.001
    m.update(profile=profile,design=design,bank=bank,ratio=ratio,
             mean_basement_C=float(np.mean([r['basement_C'] for r in rows])),
             mean_upstairs_C=float(np.mean([r['upstairs_C'] for r in rows])),
             basement_degree_hours=sum(max(0.,r['basement_C']-24)*dt/3600 for r in rows),
             peak_input_W=max(r['heat_in_TEG_W'] for r in rows),
             cost_proxy_USD=0 if n==0 else 15*n+75*bank)
    m['screen_pass']=m['peak_input_W']<=1000 and m['peak_supply_C']<=80
    return m


def main():
    rows=[run(p,d) for p in PROFILES for d in DESIGNS]
    ref=next(r for r in rows if r['profile']=='reference' and r['design']=='heater')
    for r in rows:
        control=next(c for c in rows if c['profile']==r['profile'] and c['design']=='heater')
        r['extra_displaced_kWh']=control['backup_kWh']-r['backup_kWh']
        r['total_displaced_vs_reference_heater_kWh']=ref['backup_kWh']-r['backup_kWh']
        r['incremental_savings_USD']=180*(r['extra_displaced_kWh']*5.11/(138500*.85/3412.141633)+r['dc_kWh']*.352)
        r['savings_vs_reference_heater_USD']=180*(r['total_displaced_vs_reference_heater_kWh']*5.11/(138500*.85/3412.141633)+r['dc_kWh']*.352)
    good=[r for r in rows if r['screen_pass'] and r['design']!='heater']
    winners=[max(good,key=lambda r:r['dc_kWh']),max(good,key=lambda r:r['savings_vs_reference_heater_USD']),min(good,key=lambda r:r['basement_degree_hours'])]
    for r in rows:
        print(r['profile'],r['design'],*(round(r[k],6) for k in ('dc_kWh','rad_kWh','backup_kWh','peak_basement_C','mean_basement_C','basement_degree_hours','incremental_savings_USD','savings_vs_reference_heater_USD','peak_input_W','peak_supply_C')),r['screen_pass'])
    for p,d in sorted({(r['profile'],r['design']) for r in winners} | {('reference','electric'),('reference','heating')}):
        coarse=next(r for r in rows if r['profile']==p and r['design']==d)
        fine=run(p,d,60)
        errs={k:abs(fine[k]-coarse[k])/max(abs(fine[k]),1e-9) for k in ('dc_kWh','rad_kWh','backup_kWh')}
        print('refinement',p,d,errs)
        assert max(errs.values())<.02
    out=Path(__file__).with_name('l07_results.csv')
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('sha256',hashlib.sha256(out.read_bytes()).hexdigest())
    print('accepted',sum(r['screen_pass'] for r in rows),'of',len(rows))
    print('max residual',max(r['energy_residual_W'] for r in rows),'max drift',max(r['cycle_drift_K'] for r in rows))

if __name__=='__main__':
    main()

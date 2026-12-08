"""L09 sampled instantaneous electrical tracking and converter sensitivity."""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import rocket_chp_transient as t
from optimize_l07 import PROFILES, DESIGNS

RATIOS=(.8,1.,1.2,1.4,1.6)
CASES={'electric_reference':('reference','electric',.5,75.),
       'heating_reference':('reference','heating',.5,75.),
       'heating_storage_split':('split','heating',1.,37.5)}


def output(p, mode, dynamic):
    if mode=='ideal': return .9*p
    # Illustrative efficiency rolloff, external standby draw, extra active tracking draw.
    eta=.9*p/(p+.1)
    return eta*p-.005-(.05 if dynamic and p>=.2 else 0.)


def run(job):
    case,policy,mode,dt=job
    profile,design,c,g=CASES[case]
    n,rs,bank,_=DESIGNS[design]
    spans=PROFILES[profile]
    power=t.FUEL_DAY*1000/sum(b-a for a,b in spans)
    def heat(hour):
        return power if any(a<=hour<b for a,b in spans) else 0.
    def controller(tb,tr,n,rs):
        dynamic=policy=='tracking'
        ratios=RATIOS if dynamic and tb>tr+1e-8 else (1. if dynamic else float(policy),)
        choices=[(t.chp(tb,tr,n,rs,r),r) for r in ratios]
        state,ratio=max(choices,key=lambda a:a[0][2])
        return state,output(state[2],mode,dynamic),ratio
    old=t.CAP.copy(),t.GM,t.AREA
    try:
        t.CAP[1]=c*3.6e6;t.CAP[2]=old[0][2]*bank/2
        t.GM,t.AREA=g,3.25*bank
        m,rows=t.simulate(n,rs,0.,dt=dt,warm_days=20,profile=heat,controller=controller)
    finally:
        t.CAP[:],t.GM,t.AREA=old
    assert abs(m['fuel_kWh']/t.FUEL_DAY-1)<.001
    gross=sum(r['gross_W']*dt/3.6e6 for r in rows)
    active=[r for r in rows if r['gross_W']>=.2]
    m.update(case=case,policy=str(policy),converter=mode,capacity_kWh_K=c,conductance_W_K=g,
             gross_kWh=gross,loss_and_aux_kWh=gross-m['dc_kWh'],
             active_hours=len(active)*dt/3600,
             ratio_min=min((r['load_ratio'] for r in active),default=0.),
             ratio_max=max((r['load_ratio'] for r in active),default=0.),
             peak_input_W=max(r['heat_in_TEG_W'] for r in rows))
    m['screen_pass']=m['peak_input_W']<=1000 and m['peak_supply_C']<=80
    return m


def key(r): return r['case'],r['policy'],r['converter']


def main():
    assert t.chp(40,40,8,.06,1.)[:4]==(0.,0.,0.,0.)
    qh,qc,p,f,_,_=t.chp(160,30,8,.06,float('inf'))
    assert qh>0 and qc>0 and f>0 and p==0 and abs(qh-qc)<1e-8
    jobs=[(c,str(r),mode,120) for c in CASES for mode in ('ideal','lossy') for r in RATIOS]
    jobs += [(c,'tracking',mode,120) for c in CASES for mode in ('ideal','lossy')]
    with ProcessPoolExecutor(max_workers=6) as pool:
        rows=list(pool.map(run,jobs))
    index={key(r):r for r in rows}
    assert len(index)==len(jobs)
    for c in CASES:
        p,d,cap,g=CASES[c]
        name='l08_results.csv' if cap==1. else 'l07_results.csv'
        path=Path(__file__).parent/'results'/name
        if not path.exists():path=Path(__file__).with_name(name)
        with path.open(newline='') as f: prior=list(csv.DictReader(f))
        a=next(r for r in prior if r['profile']==p and r['design']==d and (cap!=1. or (float(r['capacity_kWh_K']),float(r['conductance_W_K']))==(cap,g)))
        for k in ('dc_kWh','rad_kWh','backup_kWh','peak_basement_C'):
            assert abs(index[(c,'1.0','ideal')][k]-float(a[k]))<=max(1e-6,.002*abs(float(a[k])))
    checks=[]
    for c in CASES:
        for mode in ('ideal','lossy'):
            best=max((r for r in rows if r['case']==c and r['converter']==mode and r['policy']!='tracking' and r['screen_pass']),key=lambda r:r['dc_kWh'])
            dyn=index[(c,'tracking',mode)]
            print('compare',c,mode,'fixed',best['policy'],best['dc_kWh'],'tracking',dyn['dc_kWh'],'delta_Wh',(dyn['dc_kWh']-best['dc_kWh'])*1000,'tracking range',dyn['ratio_min'],dyn['ratio_max'],flush=True)
            checks.extend([(*key(best),60),(*key(dyn),60)])
    with ProcessPoolExecutor(max_workers=6) as pool:
        fines=list(pool.map(run,checks))
    for fine in fines:
        coarse=index[key(fine)]
        errors={k:abs(fine[k]-coarse[k])/max(abs(fine[k]),1e-9) for k in ('dc_kWh','rad_kWh','backup_kWh')}
        print('refine',key(fine),errors,flush=True)
        assert max(errors.values())<.02
    out=Path(__file__).with_name('l09_results.csv')
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('accepted',sum(r['screen_pass'] for r in rows),'of',len(rows),'max residual',max(r['energy_residual_W'] for r in rows),'max drift',max(r['cycle_drift_K'] for r in rows),flush=True)

if __name__=='__main__':main()

"""L10-PUMP screening with an assumed pump curve, not a controller or installation design."""
import csv
from dataclasses import replace
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import brentq
import optimize_l10 as s

t=s.t
# Endpoints from TS5-A12-5PV specification; interpolation and constant draw assumed.
HEAD=t.RHO*9.81*1.6; FREE=8.4; WATTS=5.

def assisted(tb,tw,c):
    n=c.modules; g=t.ALPHA/(t.RI*(1+c.ratio)); coeff=9.81*t.H*t.BETA*60000/t.CP
    def pressure(f): return HEAD*max(0.,1-f/FREE)
    def loss(f): return c.loss*(t.A*f+t.B*f*f)
    f0=brentq(lambda f:loss(f)-pressure(f),0,FREE)
    if tb<=tw+1e-8:return (0.,0.,0.,f0,tw,tw)
    def state(f):
        q=f*(loss(f)-pressure(f))/coeff
        q=max(0.,q); ts=tw+q*60000/(2*f*t.RHO*t.CP)
        rc=t.R_C*(1-c.film_fraction+c.film_fraction*f**(-.8));tc=ts+rc*q
        a=n*(t.K+t.ALPHA*(tc+273.15)*g);b=n*.5*g*g*t.RI
        d=2*q/(a+np.sqrt(a*a+4*b*q));th=tc+d;p=n*g*g*t.RI*c.ratio*d*d
        return th+c.source_R*(q+p)-tb,q,p,ts,th,tc
    upper=max(FREE, t.flow((tb-tw)/c.source_R/c.loss)+FREE)
    f=brentq(lambda f:state(f)[0],f0,upper,xtol=1e-10)
    err,q,p,ts,th,tc=state(f)
    assert abs(err)<1e-5 and th>=tc>=ts>=tw and 0<=p/(q+p)<=1-(tc+273.15)/(th+273.15)+1e-12
    assert pressure(f)*f/60000<=WATTS
    return q+p,q,p,f,ts,th

def dispatch(trace,dt,capacity):
    # DC bus: direct first, then charge/discharge, then grid; no grid charging.
    # Cyclic initial condition via iteration. Battery efficiencies 0.95 each direction.
    soc=0.; eta=.95
    for day in range(300):
        start=soc; grid=spill=direct=loss=0.
        for gen,pump in trace*dt/3600:
            demand=pump
            use=min(gen,demand);direct+=use; surplus=gen-use; deficit=demand-use
            charge=min(surplus,(capacity-soc)/eta);soc+=charge*eta
            deliver=min(deficit,soc*eta);soc-=deliver/eta
            grid+=deficit-deliver;spill+=surplus-charge;loss+=charge*(1-eta)+deliver*(1/eta-1)
            assert -1e-8<=soc<=capacity+1e-8
        if abs(soc-start)<1e-8:break
    assert abs(soc-start)<1e-8
    gen,pump=trace.sum(axis=0)*dt/3600
    assert abs(gen+grid-pump-spill-loss-(soc-start))<1e-7
    return dict(grid_Wh=grid,unused_Wh=spill,direct_Wh=direct,battery_loss_Wh=loss,soc_Wh=soc,pump_Wh=pump,net_Wh=spill-grid)


def run(job):
    n,emitter,dhw,policy,dt=job
    c=s.Config(modules=n,emitter=emitter,emitter_capacity=.09 if emitter=='cast_iron' else .03,ua=400. if dhw else 0.,buffer_capacity=.2 if dhw else 0.)
    def assist(tb,tw,c,fuel,draw):
        on=(policy=='input' and fuel>0) or (policy=='input_draw' and (fuel>0 or (dhw and draw>0))) or (policy=='draw' and dhw and draw>0)
        return (assisted(tb,tw,c),WATTS) if on else (s.collector(tb,tw,c),0.)
    m,trace=s.simulate(c,dt,assist=assist,trace=True)
    rows=[]
    for cap in (0.,24.,96.):
        r=dict(m,policy=policy,battery_usable_Wh=cap,**dispatch(trace,dt,cap));rows.append(r)
    return rows

def main():
    cases=[(n,e,d,p,120) for n in (8,20) for e in ('cast_iron','baseboard') for d in (False,True) for p in (('passive','input','input_draw','draw') if d else ('passive','input'))]
    with ProcessPoolExecutor(max_workers=6) as pool: rows=[r for group in pool.map(run,cases) for r in group]
    for r in rows:
        b=next(x for x in rows if x['modules']==r['modules'] and x['emitter']==r['emitter'] and x['ua']==r['ua'] and x['policy']=='passive' and x['battery_usable_Wh']==r['battery_usable_Wh'])
        r['delta_space_kWh']=b['backup_kWh']-r['backup_kWh'];r['delta_dhw_kWh']=r['dhw_kWh']-b['dhw_kWh']
        # Unused energy valued at retail only as an optimistic displaced-load scenario.
        r['delta_value_COP1_USD']=180*(.352*(r['delta_dhw_kWh']+(r['net_Wh']-b['net_Wh'])/1000)+5.11/(138500*.85/3412.141633)*r['delta_space_kWh'])
        r['delta_value_COP3_USD']=180*(.352*(r['delta_dhw_kWh']/3+(r['net_Wh']-b['net_Wh'])/1000)+5.11/(138500*.85/3412.141633)*r['delta_space_kWh'])
    good=[r for r in rows if r['screen_pass'] and r['policy']!='passive']
    for k in ('delta_value_COP1_USD','delta_value_COP3_USD','net_Wh','dhw_kWh'):
        r=max(good,key=lambda r:r[k]);print('winner',k,{x:r[x] for x in ('modules','emitter','ua','policy','battery_usable_Wh','dc_Wh','pump_Wh','grid_Wh','unused_Wh','net_Wh','dhw_kWh','rad_kWh','delta_space_kWh','delta_dhw_kWh','delta_value_COP1_USD','delta_value_COP3_USD','peak_flow_L_min')},flush=True)
    picks={ (r['modules'],r['emitter'],bool(r['ua']),r['policy'],60) for r in [max(good,key=lambda r:r['delta_value_COP1_USD']),max(good,key=lambda r:r['delta_value_COP3_USD']),max(good,key=lambda r:r['net_Wh'])] }
    for case in sorted(picks):
        for r in run(case):
            old=next(x for x in rows if all(x[k]==r[k] for k in ('modules','emitter','ua','policy','battery_usable_Wh')))
            errs={k:abs(r[k]-old[k])/max(abs(r[k]),1e-8) for k in ('dc_Wh','rad_kWh','dhw_kWh','backup_kWh')};print('refine',case,r['battery_usable_Wh'],errs,flush=True);assert max(errs.values())<.02
    with Path(__file__).with_name('pump_results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('cases',len(cases),'rows',len(rows),'screen',sum(r['screen_pass'] for r in rows),'res',max(r['energy_residual_W'] for r in rows),flush=True)
if __name__=='__main__':main()

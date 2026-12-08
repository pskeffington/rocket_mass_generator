"""Pass V: lumped transient scenario, not an installation design.
Run: python rocket_chp_transient.py (numpy, scipy; prior rocket_chp_model.py).
Temperature in Celsius except absolute T in thermoelectric equations; W, J, s.
"""
import csv
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from rocket_chp_model import ALPHA, RI, K, CP, CONVERTER, RAD

DAY=86400.; DAYS=180; FUEL_DAY=3*20e6/3412.141633/180 # kWh/day, three cords
EFF=.75; BURN_H=6.; BURN_W=FUEL_DAY*1000/BURN_H
# effective capacitances (J/K): barrel node, masonry, radiator+water, basement, upstairs
CAP=np.array([.010,.50,.045,3.,5.])*3.6e6
SET=np.array([18.,20.]); H=3.; AREA=6.5; R_C=.02; BETA=.00035; RHO=992.; A=60.; B=40.
# Loss conductances W/K: barrel to basement, masonry to basement, basement-outside,
# upstairs-outside, interzone. Constant approximations, no measured building data.
GB,GM,GO_B,GO_U,G_BU=13.5,75.,80.,160.,100.
RATIO=1.1821621671131108


def flow(q):
    if q<=0: return 0.
    rhs=9.81*H*BETA*60000/CP*q
    return brentq(lambda f:A*f*f+B*f**3-rhs,0.,max(1.,(rhs/B)**(1/3)),xtol=1e-10)


def chp(tb,tr,n,rs,ratio=None):
    ratio=RATIO if ratio is None else ratio
    # One-way buoyant heat transport approximation; reverse conduction neglected.
    if n==0 or tb<=tr+1e-8: return (0.,0.,0.,0.,tr,tr)
    g=0. if np.isinf(ratio) else ALPHA/(RI*(1+ratio)); pcoef=0. if np.isinf(ratio) else n*g*g*RI*ratio
    coeff=9.81*H*BETA*60000/CP
    def state(f):
        q=(A*f*f+B*f**3)/coeff
        ts=tr+q*60000/(f*RHO*CP) if f else tr
        tc=ts+R_C*q # cold plate referred to hottest coolant, conservative
        lin=n*(K+ALPHA*(tc+273.15)*g); quad=n*.5*g*g*RI
        d=2*q/(lin+np.sqrt(lin*lin+4*quad*q))
        p=pcoef*d*d; th=tc+d
        return th,tc,ts,f,p
    def balance(f):
        th,tc,ts,_,p=state(f)
        q=(A*f*f+B*f**3)/coeff
        return th+rs*(q+p)-tb
    f=brentq(balance,0.,flow((tb-tr)/rs),xtol=1e-10)
    q=(A*f*f+B*f**3)/coeff
    th,tc,ts,f,p=state(f)
    assert abs((tb-th)/rs-q-p)<1e-4
    assert th>=tc>=ts>=tr and 0<=p/(q+p)<=1-(tc+273.15)/(th+273.15)+1e-12
    return q+p,q,p,f,ts,th


def simulate(n,rs,outside=0.,dt=120.,warm_days=10,profile=None,controller=None):
    x=np.array([18.,18.,20.,18.,20.]); records=[]; step_count=round(DAY/dt)
    last_start=None; max_res=0.
    for day in range(warm_days+1):
        start=x.copy(); rows=[]
        for k in range(step_count):
            hour=k*dt/3600; tb,tm,tr,tbroom,tu=x
            fuel=(BURN_W if 6<=hour<6+BURN_H else 0.) if profile is None else profile(hour)
            useful=EFF*fuel
            if controller is None:
                qh,qc,p,f,ts,th=chp(tb,tr,n,rs)
                net=p*CONVERTER; ratio=RATIO
            else:
                (qh,qc,p,f,ts,th),net,ratio=controller(tb,tr,n,rs)
            # No radiator in baseline. Signed room exchange for thermal inertia.
            rad=RAD*AREA*np.sign(tr-tu)*abs(tr-tu)**1.3 if n else 0.
            qb=GB*(tb-tbroom); qm=GM*(tm-tbroom)
            inter=G_BU*(tbroom-tu); ob=GO_B*(tbroom-outside); ou=GO_U*(tu-outside)
            rates=np.array([.2*useful-qb-qh,.8*useful-qm,qc-rad,qb+qm-inter-ob+p-net,rad+inter-ou])
            # Ideal conventional backup: add enough energy to keep each room at setpoint.
            backup=np.maximum(0.,(SET-x[3:])*CAP[3:]/dt-rates[3:]); rates[3:]+=backup
            xn=x+dt*rates/CAP
            residual=np.dot(CAP,xn-x)/dt-(useful+backup.sum()-ob-ou-net)
            max_res=max(max_res,abs(residual)); x=xn
            if day==warm_days:
                rows.append(dict(hour=hour,barrel_C=tb,masonry_C=tm,radiator_return_C=tr,basement_C=tbroom,upstairs_C=tu,supply_C=ts,hot_face_C=th,flow_L_min=f,radiator_W=rad,net_W=net,fuel_W=fuel,backup_basement_W=backup[0],backup_upstairs_W=backup[1],envelope_loss_W=ob+ou,heat_in_TEG_W=qh,gross_W=p,load_ratio=ratio))
        if day==warm_days: records=rows; last_start=start
    drift=float(np.max(abs(x-last_start))); assert max_res<1e-5; assert drift<.02
    def integral(key): return sum(r[key] for r in records)*dt/3.6e6
    metrics=dict(modules=n,source_R=rs,outside_C=outside,step_s=dt,fuel_kWh=integral('fuel_W'),rad_kWh=integral('radiator_W'),dc_kWh=integral('net_W'),backup_kWh=integral('backup_basement_W')+integral('backup_upstairs_W'),backup_upstairs_kWh=integral('backup_upstairs_W'),loss_kWh=integral('envelope_loss_W'),postfire_dc_kWh=sum(r['net_W']*dt/3.6e6 for r in records if r['fuel_W']==0.),peak_dc_W=max(r['net_W'] for r in records),peak_rad_W=max(r['radiator_W'] for r in records),peak_supply_C=max(r['supply_C'] for r in records),peak_barrel_C=max(r['barrel_C'] for r in records),peak_masonry_C=max(r['masonry_C'] for r in records),peak_basement_C=max(r['basement_C'] for r in records),peak_upstairs_C=max(r['upstairs_C'] for r in records),peak_flow=max(r['flow_L_min'] for r in records),cycle_drift_K=drift,energy_residual_W=max_res)
    return metrics,records

if __name__=='__main__':
    out=Path(__file__).parent; results=[]
    for weather in [0.,5.,-10.]:
        for label,n,rs in [('heater_only',0,.14),('baseline',8,.14),('optimized',14,.06)]:
            m,rows=simulate(n,rs,weather); m['scenario']=label
            # Ideal two-zone conventional-only demand, with both rooms at setpoints.
            base=(GO_B*(SET[0]-weather)+GO_U*(SET[1]-weather))*24/1000
            m['displaced_heat_kWh']=base-m['backup_kWh']; m['season_savings_USD']=DAYS*(m['displaced_heat_kWh']/(138500*.85/3412.141633)*5.11+m['dc_kWh']*.352)-3*200
            results.append(m)
            print(label,weather, {k:round(v,3) for k,v in m.items() if isinstance(v,(int,float))})
            if weather==0.:
                with (out/f'rocket_chp_daily_{label}.csv').open('w',newline='') as f:
                    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    with (out/'rocket_chp_transient_summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=results[0]);w.writeheader();w.writerows(results)
    # step refinement
    fine,_=simulate(14,.06,0.,dt=60.)
    coarse=next(m for m in results if m['scenario']=='optimized' and m['outside_C']==0.)
    for key in ['rad_kWh','dc_kWh','backup_kWh']:
        relative=abs(fine[key]-coarse[key])/max(abs(fine[key]),1e-9)
        print('step refinement',key,relative); assert relative<.02

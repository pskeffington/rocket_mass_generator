"""Exploratory steady-state rocket heater / TEG / gravity radiator model.
Run: python rocket_chp_model.py (requires numpy, scipy).
All design parameters are assumed unless explicitly measured. Not installation guidance.
"""
import csv
from pathlib import Path
import numpy as np
from scipy.optimize import root

ALPHA, RI, K, CP, CONVERTER = .045, 2.9, .60, 4186., .90
RAD = .3748 * .293071 * 10.7639 * 1.8**1.3

def rho(t):
    return 1000*(1-(t+288.9414)/(508929.2*(t+68.12963))*(t-3.9863)**2)

def solve(n, ratio, area, height, source_r=.14, ambient=20., source=200., cold_r=.02, a=60., b=40.):
    # Flow f in L/min, pressure loss a*f+b*f*f in Pa (assumed whole-loop fit).
    def residual(x):
        th, tc, ts, tr, f = x
        i=ALPHA*(th-tc)/(RI*(1+ratio))
        qh=n*(K*(th-tc)+ALPHA*(th+273.15)*i-.5*i*i*RI)
        qc=n*(K*(th-tc)+ALPHA*(tc+273.15)*i+.5*i*i*RI)
        tm=(ts+tr)/2
        return [(source-th)/source_r-qh, (tc-tm)/cold_r-qc,
                f*rho(tm)/60000*CP*(ts-tr)-qc,
                RAD*area*max(tm-ambient,0)**1.3-qc,
                9.81*height*(rho(tr)-rho(ts))-a*f-b*f*abs(f)]
    s=root(residual,[145,45,40,30,1.2])
    th,tc,ts,tr,f=s.x
    err=max(abs(np.asarray(residual(s.x))))
    if not(s.success and err<1e-4 and source>=th>=tc>=max(ts,tr) and ts>tr>=ambient and f>0):
        return None
    i=ALPHA*(th-tc)/(RI*(1+ratio))
    p=n*i*i*RI*ratio
    qh=(source-th)/source_r
    qc=RAD*area*((ts+tr)/2-ambient)**1.3
    assert abs(qh-qc-p)<1e-4
    assert 0<=p/qh<=1-(tc+273.15)/(th+273.15)
    return dict(modules=n,load_ratio=ratio,area_m2=area,height_m=height,source_R_K_W=source_r,source_C=source,room_C=ambient,hot_C=th,cold_C=tc,supply_C=ts,return_C=tr,flow_L_min=f,head_Pa=9.81*height*(rho(tr)-rho(ts)),heat_in_W=qh,radiator_W=qc,gross_W=p,net_W=p*CONVERTER,residual=err)

def optimize(area,height,source_r=.14,ambient=20.,source=200.):
    candidates=[solve(n,r,area,height,source_r,ambient,source) for n in range(1,25) for r in np.geomspace(.3,4,35)]
    return max((c for c in candidates if c),key=lambda c:c['net_W'])

if __name__=='__main__':
    results=[]
    for area in [3.25,6.5,9.75,13.]:
        results.append(optimize(area,3.))
    for h in [1.5,6.]:
        results.append(optimize(6.5,h))
    for r in [.06,.26]:
        results.append(optimize(6.5,3.,r))
    # Separate baseline heat-source sensitivity, retaining the nominal geometry.
    for t in [120.,160.,240.]:
        results.append(optimize(6.5,3.,source=t))
    for d in results:
        d['season_radiator_kWh']=d['radiator_W']*1080/1000
        d['season_electric_kWh']=d['net_W']*1080/1000
        print(' '.join(f'{k}={v:.3f}' for k,v in d.items()))
    with Path(__file__).with_name('rocket_chp_results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=results[0].keys());w.writeheader();w.writerows(results)
    print('Energy and Carnot checks passed for all accepted solutions.')
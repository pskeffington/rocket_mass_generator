"""Steady emitter screening. No hydraulic or installation certification."""
import csv
from itertools import product
from pathlib import Path
import numpy as np
from scipy.optimize import root
from rocket_chp_model import ALPHA, RI, K, CP, CONVERTER, RAD, rho

C_BB=580/1.15*.293071/(115/1.8)**1.4

def solve(emitter,length,mult,n):
    c,exponent=(RAD*13,1.3) if emitter=='cast_iron' else (C_BB*length,1.4)
    def balances(x):
        th,tc,ts,tr,f=x
        i=ALPHA*(th-tc)/(RI*2.2)
        qh=n*(K*(th-tc)+ALPHA*(th+273.15)*i-.5*i*i*RI)
        qc=n*(K*(th-tc)+ALPHA*(tc+273.15)*i+.5*i*i*RI)
        tm=(ts+tr)/2
        return [(200-th)/.06-qh,(tc-tm)/.02-qc,f*rho(tm)/60000*CP*(ts-tr)-qc,c*max(tm-20,0)**exponent-qc,9.81*3*(rho(tr)-rho(ts))-mult*(60*f+40*f*abs(f))]
    s=root(balances,[145,45,40,30,1.2]);th,tc,ts,tr,f=s.x
    err=max(abs(np.asarray(balances(s.x))))
    assert s.success and err<1e-4 and 200>=th>=tc>=ts>tr>=20 and f>0
    qh=(200-th)/.06;qc=c*((ts+tr)/2-20)**exponent
    p=n*(ALPHA*(th-tc)/(RI*2.2))**2*RI*1.2
    assert abs(qh-qc-p)<1e-4 and 0<=p/qh<=1-(tc+273.15)/(th+273.15)
    return dict(emitter=emitter,active_ft=length,loss_multiplier=mult,modules=n,hot_C=th,cold_C=tc,mean_water_C=(ts+tr)/2,supply_C=ts,return_C=tr,flow_L_min=f,heat_input_W=qh,space_W=qc,net_W=CONVERTER*p,residual=err,screen_pass=qh<=1000 and ts<=80)

def main():
    cases=[('cast_iron',0,1,n) for n in (8,20)]+[('baseboard',l,m,n) for l,m,n in product((20,40,60),(1,2),(8,20))]
    rows=[solve(*case) for case in cases]
    with Path(__file__).with_name('baseboard_steady.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for r in rows:print(r['emitter'],r['active_ft'],r['loss_multiplier'],r['modules'],*[round(r[k],3) for k in ('mean_water_C','cold_C','flow_L_min','space_W','net_W','heat_input_W')],r['screen_pass'])
    print('max residual',max(r['residual'] for r in rows),'accepted',sum(r['screen_pass'] for r in rows),'of',len(rows))
if __name__=='__main__':main()

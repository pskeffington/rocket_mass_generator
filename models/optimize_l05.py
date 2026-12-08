"""L05 discrete steady-state screening, not installation guidance."""
import csv
from math import sqrt
from pathlib import Path
import numpy as np
from rocket_chp_model import solve, ALPHA, RI, K, CONVERTER

# Illustrative cost coefficients only; collector cost is unknown.
MODULE_COST, RADIATOR_COST = 15, 75

def seed(r):
    tmean=(r['hot_C']+r['cold_C'])/2+273.15
    z=ALPHA**2*tmean/(RI*K)
    rext=r['source_R_K_W']+(r['cold_C']-r['room_C'])/r['radiator_W']
    return 1/(rext*K*sqrt(1+z)),sqrt(1+z)

def sweep():
    rows=[]; total=0; failed=0; excluded=0
    for rs in (.06,.14,.26):
        for bank in range(1,5):
            for n in range(1,25):
                for ratio in np.geomspace(.3,4,35):
                    total+=1
                    r=solve(n,ratio,3.25*bank,3.,rs)
                    if r is None:
                        failed+=1; continue
                    # Research domain screening only, not safety limits.
                    if r['heat_in_W']>1000 or r['supply_C']>80:
                        excluded+=1; continue
                    r.update(bank=bank,cost_proxy_USD=MODULE_COST*n+RADIATOR_COST*bank)
                    r['seed_modules'],r['seed_ratio']=seed(r)
                    rows.append(r)
    return rows,total,failed,excluded

def frontier(rows):
    # Compare within the same collector-resistance scenario; collector cost unknown.
    result=[]
    for rs in (.06,.14,.26):
        group=sorted((r for r in rows if r['source_R_K_W']==rs),key=lambda r:r['cost_proxy_USD'])
        # Strict dominance: no worse cost, net electricity, or heat, at least one better.
        for i,r in enumerate(group):
            if not any(s['net_W']>=r['net_W'] and s['radiator_W']>=r['radiator_W'] and (s['cost_proxy_USD']<r['cost_proxy_USD'] or s['net_W']>r['net_W'] or s['radiator_W']>r['radiator_W']) for s in group if s['cost_proxy_USD']<=r['cost_proxy_USD']):
                result.append(r)
    return result

def write(name,rows):
    with Path(__file__).with_name(name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

if __name__=='__main__':
    rows,total,failed,excluded=sweep()
    print('attempted',total,'accepted',len(rows),'unresolved',failed,'screen_excluded',excluded)
    assert total==len(rows)+failed+excluded
    assert all(abs(r['heat_in_W']-r['radiator_W']-r['gross_W'])<1e-4 for r in rows)
    assert all(0<=r['gross_W']/r['heat_in_W']<=1-(r['cold_C']+273.15)/(r['hot_C']+273.15) for r in rows)
    best=[]
    for rs in (.06,.14,.26):
        for bank in range(1,5):
            r=max((r for r in rows if r['source_R_K_W']==rs and r['bank']==bank),key=lambda r:r['net_W'])
            best.append(r)
            print('best',rs,bank,'N',r['modules'],'ratio',round(r['load_ratio'],3),'net',round(r['net_W'],3),'heat',round(r['radiator_W'],2),'seed',round(r['seed_modules'],2),round(r['seed_ratio'],3))
    p=frontier(rows)
    print('Pareto rows',len(p));write('l05_best.csv',best);write('l05_pareto.csv',p)
    # Local load grid refinement around nominal best at two radiators.
    r=next(r for r in best if r['source_R_K_W']==.14 and r['bank']==2)
    fine=max((s for n in range(1,25) for ratio in np.geomspace(.3,4,141) if (s:=solve(n,ratio,6.5,3.,.14)) is not None and s['heat_in_W']<=1000 and s['supply_C']<=80),key=lambda s:s['net_W'])
    print('nominal refinement relative gain',fine['net_W']/r['net_W']-1,'modules',fine['modules'])

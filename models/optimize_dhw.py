"""L10-DHW: isolated heat-recovery model, not plumbing guidance."""
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import numpy as np
import rocket_chp_transient as t

DRAWS=((6.5,6.5+10/60),(12.5,12.5+20/60),(19.,19.+10/60))
DESIGNS={'electric':(8,.5,75.,((6,12),)), 'heating':(20,.5,75.,((6,12),)), 'storage_split':(20,1.,37.5,((6,9),(15,18)))}
CH=5.11/(138500*.85/3412.141633); CE=.352

def run(job):
    design,buf,ua,dt=job
    n,cm,gm,spans=DESIGNS[design]
    cap=t.CAP.copy();cap[1]=cm*3.6e6;cap[2]=(.09+buf)*3.6e6
    gb=10*buf # assumed buffer jacket conductance, W/K
    hours=np.arange(round(t.DAY/dt))*dt/3600
    fuel=np.zeros(len(hours));draw=np.zeros(len(hours))
    for a,b in spans: fuel[(hours>=a)&(hours<b)]=t.FUEL_DAY*1000/sum(v-u for u,v in spans)
    for a,b in DRAWS: draw[(hours>=a-1e-9)&(hours<b-1e-9)]=3.785411784/60
    cdot=draw*t.CP;mask=cdot>0;hx=np.zeros(len(hours));hx[mask]=-np.expm1(-ua/cdot[mask])*cdot[mask]
    x=np.array([18.,18.,20.,18.,20.]);maxres=0.
    for day in range(41):
        start=x.copy();rows=[]
        for k,hour in enumerate(hours):
            tb,tm,tw,bas,up=x;useful=t.EFF*fuel[k]
            qh,qc,p,f,ts,th=t.chp(tb,tw,n,.06,1.2);net=.9*p
            qd=hx[k]*max(0.,min(tw,49.)-10.)
            rad=t.RAD*13*np.sign(tw-up)*abs(tw-up)**1.3
            qb=t.GB*(tb-bas);qm=gm*(tm-bas);loss=gb*(tw-bas)
            inter=t.G_BU*(bas-up);ob=t.GO_B*bas;ou=t.GO_U*up
            rates=np.array([.2*useful-qb-qh,.8*useful-qm,qc-rad-qd-loss,qb+qm+loss-inter-ob+p-net,rad+inter-ou])
            backup=np.maximum(0.,(t.SET-x[3:])*cap[3:]/dt-rates[3:]);rates[3:]+=backup
            xn=x+dt*rates/cap
            res=np.dot(cap,xn-x)/dt-(useful+backup.sum()-ob-ou-net-qd)
            maxres=max(maxres,abs(res));assert np.all(np.isfinite(xn))
            rows.append((net,qd,rad,backup.sum(),bas,tw,ts,qh,loss,ob+ou,10+qd/cdot[k] if mask[k] else 10));x=xn
        drift=max(abs(x-start))
        if day>=19 and drift<.0001:break
    assert drift<.02 and maxres<1e-5
    a=np.array(rows);e=a.sum(axis=0)*dt/3.6e6
    fk=fuel.sum()*dt/3.6e6;gal=draw.sum()*dt/3.785411784
    assert abs(fk/t.FUEL_DAY-1)<.001 and abs(gal-40)<1e-6
    assert np.all(a[:,10]<=49+1e-9) and np.all(a[mask,10]<=np.maximum(10,a[mask,5])+1e-9)
    assert e[1]<=draw.sum()*dt*t.CP*39/3.6e6+1e-9
    return dict(design=design,buffer_kWh_K=buf,UA_W_K=ua,dt_s=dt,fuel_kWh=fk,draw_gal=gal,dc_Wh=e[0]*1000,dhw_kWh=e[1],rad_kWh=e[2],backup_kWh=e[3],mean_basement_C=a[:,4].mean(),peak_basement_C=a[:,4].max(),overheat_degree_h=np.maximum(a[:,4]-24,0).sum()*dt/3600,mean_draw_out_C=a[mask,10].mean(),peak_draw_out_C=a[mask,10].max(),peak_supply_C=a[:,6].max(),peak_input_W=a[:,7].max(),buffer_room_kWh=e[8],envelope_kWh=e[9],cycle_drift_K=drift,energy_residual_W=maxres,days=day+1,screen_pass=bool(a[:,6].max()<=80 and a[:,7].max()<=1000))

def enrich(rows):
    for r in rows:
        b=next(s for s in rows if (s['design'],s['dt_s'],s['buffer_kWh_K'],s['UA_W_K'])==(r['design'],r['dt_s'],0,0))
        r['extra_backup_kWh']=r['backup_kWh']-b['backup_kWh'];r['extra_dc_Wh']=r['dc_Wh']-b['dc_Wh']
        for cop in (1,3):r[f'season_incremental_COP{cop}_USD']=180*(CE*(r['dhw_kWh']/cop+r['extra_dc_Wh']/1000)-CH*r['extra_backup_kWh'])
    return rows

def main():
    jobs=[(d,b,u,120) for d in DESIGNS for b,u in [(0,0),*product((0,.1,.2),(50,150,400))]]
    with ProcessPoolExecutor(max_workers=5) as pool:rows=enrich(list(pool.map(run,jobs)))
    good=[r for r in rows if r['screen_pass']]
    keys=set()
    for d in DESIGNS:
        g=[r for r in good if r['design']==d]
        for label,r in [('BASE',next(r for r in g if r['UA_W_K']==0)),('BEST',max(g,key=lambda r:r['season_incremental_COP1_USD'])),('PASS',max((r for r in g if r['buffer_kWh_K']==0),key=lambda r:r['season_incremental_COP1_USD']))]:
            print(label,r,flush=True);keys.add((r['design'],r['buffer_kWh_K'],r['UA_W_K']))
    with ProcessPoolExecutor(max_workers=5) as pool:fine=list(pool.map(run,[(d,b,u,60) for d,b,u in sorted(keys)]))
    for r in fine:
        c=next(s for s in rows if (s['design'],s['buffer_kWh_K'],s['UA_W_K'])==(r['design'],r['buffer_kWh_K'],r['UA_W_K']))
        err={k:abs(r[k]-c[k])/max(abs(r[k]),1e-9) for k in ('dc_Wh','dhw_kWh','rad_kWh','backup_kWh')}
        print('REFINE',r['design'],r['buffer_kWh_K'],r['UA_W_K'],err,flush=True);assert max(err.values())<.02
    with Path(__file__).with_name('dhw_results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('SCREEN',len(good),len(rows),'RES',max(r['energy_residual_W'] for r in rows),'DRIFT',max(r['cycle_drift_K'] for r in rows),flush=True)

if __name__=='__main__':main()

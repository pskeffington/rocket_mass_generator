"""Transient candidate screening; not installation guidance."""
import csv
from pathlib import Path
import rocket_chp_transient as t

def run(n, rs, bank, ratio, dt=120, outside=0):
    old = t.AREA, t.RATIO, t.CAP[2]
    try:
        t.AREA, t.RATIO = 3.25*bank, ratio
        t.CAP[2] = old[2]*bank/2
        m, rows = t.simulate(n,rs,outside,dt=dt)
    finally:
        t.AREA,t.RATIO,t.CAP[2]=old
    m.update(bank=bank,ratio=ratio,peak_input_W=max(r['heat_in_TEG_W'] for r in rows))
    return m

def main():
    base=run(0,.14,2,1.1821621671131108)
    rows=[]
    for rs,counts in ((.14,(4,8,12)),(.06,(8,14,20))):
        for bank in (1,2,4):
            for ratio in (1.,1.5):
                for n in counts:
                    m=run(n,rs,bank,ratio)
                    m['extra_displaced_kWh']=base['backup_kWh']-m['backup_kWh']
                    m['season_dc_kWh']=180*m['dc_kWh']
                    m['incremental_savings_USD']=180*(m['extra_displaced_kWh']*5.11/(138500*.85/3412.141633)+m['dc_kWh']*.352)
                    m['cost_proxy_USD']=15*n+75*bank
                    m['screen_pass']=m['peak_input_W']<=1000 and m['peak_supply_C']<=80
                    rows.append(m)
    out=Path(__file__).with_name('l06_transient.csv')
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    good=[r for r in rows if r['screen_pass']]
    print('baseline backup',base['backup_kWh'],'accepted',len(good),'total',len(rows))
    for rs in (.14,.06):
        g=[r for r in good if r['source_R']==rs]
        for key in ('dc_kWh','extra_displaced_kWh','incremental_savings_USD'):
            r=max(g,key=lambda x:x[key]); print(key,{k:r[k] for k in ('source_R','modules','bank','ratio','dc_kWh','rad_kWh','extra_displaced_kWh','incremental_savings_USD','peak_basement_C','peak_input_W')})
        r=max(g,key=lambda x:x['dc_kWh']);fine=run(r['modules'],rs,r['bank'],r['ratio'],60)
        for key in ('dc_kWh','rad_kWh','backup_kWh'):
            err=abs(fine[key]-r[key])/max(abs(fine[key]),1e-9);print('refinement',rs,key,err);assert err<.02
if __name__=='__main__':main()

"""L10 shared transient research model. Not installation or safety guidance."""
import csv
from dataclasses import dataclass, asdict, replace
from itertools import product
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import brentq
import rocket_chp_transient as t

BB = 580/1.15*.293071/(115/1.8)**1.4
DRAWS = ((6.5,6.5+10/60),(12.5,12.5+20/60),(19.,19.+10/60))

@dataclass(frozen=True)
class Config:
    design: str = 'heating'
    emitter: str = 'cast_iron'
    modules: int = 20
    source_R: float = .06
    ratio: float = 1.2
    emitter_scale: float = 1.
    emitter_capacity: float = .09
    buffer_capacity: float = 0.
    ua: float = 0.
    loss: float = 1.
    interzone: float = 100.
    masonry_capacity: float = .5
    masonry_g: float = 75.
    split: bool = False
    outside: float = 0.
    inlet: float = 10.
    draw_gpm: float = 1.
    film_fraction: float = .5
    legacy: bool = False
    hx_mode: str = "finite"


def collector(tb, tw, c):
    if not c.modules or tb <= tw+1e-8:
        return 0.,0.,0.,0.,tw,tw
    g=t.ALPHA/(t.RI*(1+c.ratio)); n=c.modules
    coeff=9.81*t.H*t.BETA*60000/t.CP
    def state(f):
        q=c.loss*(t.A*f*f+t.B*f**3)/coeff
        rise=q*60000/(f*t.RHO*t.CP) if f else 0.
        ts=tw+rise*(1. if c.legacy else .5)
        r=t.R_C if c.legacy or not f else t.R_C*(1-c.film_fraction+c.film_fraction*f**(-.8))
        tc=ts+r*q
        a=n*(t.K+t.ALPHA*(tc+273.15)*g); b=n*.5*g*g*t.RI
        d=2*q/(a+np.sqrt(a*a+4*b*q)); th=tc+d
        p=n*g*g*t.RI*c.ratio*d*d
        return th+c.source_R*(q+p)-tb,q,p,ts,th,tc
    f=brentq(lambda f:state(f)[0],0.,t.flow((tb-tw)/c.source_R/c.loss),xtol=1e-10)
    err,q,p,ts,th,tc=state(f)
    assert abs(err)<1e-5 and th>=tc>=ts>=tw and 0<=p/(q+p)<=1-(tc+273.15)/(th+273.15)+1e-12
    return q+p,q,p,f,ts,th


def water_heat(tw, f, draw_kg_s, c):
    a=f*t.RHO*t.CP/60000; b=draw_kg_s*t.CP
    if not c.ua or b<=0 or tw<=c.inlet: return 0.
    if c.hx_mode == "reservoir":
        return min(-np.expm1(-c.ua/b)*b*(tw-c.inlet),b*max(0.,49-c.inlet))
    if a<=0: return 0.
    small,large=min(a,b),max(a,b); cr=small/large; ntu=c.ua/small
    if abs(1-cr)<1e-8: eps=ntu/(1+ntu)
    else:
        z=-np.expm1(-ntu*(1-cr)); eps=z/(1-cr+cr*z)
    return min(eps*small*(tw-c.inlet),b*max(0.,49-c.inlet))


def simulate(c, dt=120, assist=None, trace=False):
    cap=t.CAP.copy(); cap[1]=c.masonry_capacity*3.6e6
    cap[2]=(c.emitter_capacity+c.buffer_capacity)*3.6e6
    hours=np.arange(round(t.DAY/dt))*dt/3600
    spans=((6,9),(15,18)) if c.split else ((6,12),)
    fuel=np.zeros(len(hours)); draw=np.zeros(len(hours))
    for a,b in spans: fuel[(hours>=a)&(hours<b)]=t.FUEL_DAY*1000/6
    for a,b in DRAWS: draw[(hours>=a-1e-9)&(hours<b-1e-9)]=c.draw_gpm*3.785411784/60
    coeff,exponent=(t.RAD*13*c.emitter_scale,1.3) if c.emitter=='cast_iron' else (BB*60*c.emitter_scale,1.4)
    x=np.array([18.,18.,20.,18.,20.]); maxres=0.
    for day in range(41):
        start=x.copy(); rows=[]
        for k in range(len(hours)):
            tb,tm,tw,bas,up=x; useful=t.EFF*fuel[k]
            state, pump = (collector(tb,tw,c),0.) if assist is None else assist(tb,tw,c,fuel[k],draw[k])
            qh,qc,p,f,ts,th=state; net=.9*p
            rad=coeff*np.sign(tw-up)*abs(tw-up)**exponent if c.modules else 0.
            qd=water_heat(tw,f,draw[k],c)
            qb=t.GB*(tb-bas);qm=c.masonry_g*(tm-bas);jacket=10*c.buffer_capacity*(tw-bas)
            inter=c.interzone*(bas-up); ob=t.GO_B*(bas-c.outside); ou=t.GO_U*(up-c.outside)
            rates=np.array([.2*useful-qb-qh,.8*useful-qm,qc-rad-qd-jacket,qb+qm+jacket-inter-ob+p-net,rad+inter-ou])
            backup=np.maximum(0.,(t.SET-x[3:])*cap[3:]/dt-rates[3:]);rates[3:]+=backup
            xn=x+dt*rates/cap
            res=np.dot(cap,xn-x)/dt-(useful+backup.sum()-ob-ou-net-qd)
            maxres=max(maxres,abs(res));assert np.all(np.isfinite(xn))
            rows.append((net,rad,qd,backup.sum(),bas,up,ts,qh,f,ob+ou,pump));x=xn
        drift=float(max(abs(x-start)))
        if day>=19 and drift<.0001: break
    assert drift<.02 and maxres<1e-5
    a=np.array(rows); energy=a.sum(axis=0)*dt/3.6e6
    fk=fuel.sum()*dt/3.6e6; gal=draw.sum()*dt/3.785411784
    assert abs(fk/t.FUEL_DAY-1)<.001 and abs(gal-40*c.draw_gpm)<1e-6
    assert 0<=energy[2]<=draw.sum()*dt*t.CP*max(0.,49-c.inlet)/3.6e6+1e-9
    metrics=dict(**asdict(c),dt=dt,fuel_kWh=fk,draw_gal=gal,dc_Wh=energy[0]*1000,rad_kWh=energy[1],dhw_kWh=energy[2],backup_kWh=energy[3],mean_basement_C=a[:,4].mean(),peak_basement_C=a[:,4].max(),overheat_degree_h=np.maximum(a[:,4]-24,0).sum()*dt/3600,peak_supply_C=a[:,6].max(),peak_input_W=a[:,7].max(),mean_flow_L_min=a[:,8].mean(),peak_flow_L_min=a[:,8].max(),envelope_kWh=energy[9],cycle_drift_K=drift,energy_residual_W=maxres,screen_pass=bool(a[:,6].max()<=80 and a[:,7].max()<=1000))
    return (metrics,a[:,[0,10]]) if trace else metrics


def job(c):
    try: return simulate(c)
    except (ValueError,AssertionError,RuntimeError) as exc: return dict(**asdict(c),error=repr(exc))


def main():
    bases=[Config(design='electric',modules=8),Config(),Config(design='storage_split',masonry_capacity=1.,masonry_g=37.5,split=True)]
    cases=[]
    for b in bases:
        for inter in (100.,200.):
            cases.append(replace(b,modules=0,interzone=inter))
            for emitter,loss,dhw in product(('cast_iron','baseboard'),(1.,2.),(False,True)):
                cases.append(replace(b,emitter=emitter,emitter_capacity=.09 if emitter=='cast_iron' else .03,loss=loss,interzone=inter,ua=400. if dhw else 0.,buffer_capacity=.2 if dhw else 0.))
    cases += [replace(b,emitter='baseboard') for b in bases]
    with ProcessPoolExecutor(max_workers=4) as pool: results=list(pool.map(job,cases))
    rejected=[r for r in results if 'error' in r]; rows=[r for r in results if 'error' not in r]
    assert len(rows)+len(rejected)==len(cases)
    for r in rows:
        b=next(s for s in rows if s['design']==r['design'] and s['interzone']==r['interzone'] and s['modules']==0)
        r['space_displaced_kWh']=b['backup_kWh']-r['backup_kWh']
        for cop in (1,3):r[f'savings_COP{cop}_USD']=180*(.352*(r['dhw_kWh']/cop+r['dc_Wh']/1000)+5.11/(138500*.85/3412.141633)*r['space_displaced_kWh'])
    out=Path(__file__).parent
    for name,items in [('l10_results.csv',rows),('l10_rejected.csv',rejected)]:
        with (out/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(items[0]) if items else ['error']);w.writeheader();w.writerows(items)
    print('attempted',len(cases),'solved',len(rows),'screen',sum(r['screen_pass'] for r in rows),'rejected',len(rejected),flush=True)
    good=[r for r in rows if r['screen_pass'] and r['modules']]
    for k in ('dc_Wh','dhw_kWh','savings_COP1_USD','savings_COP3_USD','space_displaced_kWh','overheat_degree_h'):
        r=(min if k=='overheat_degree_h' else max)(good,key=lambda s:s[k]);print('winner',k,r,flush=True)
    print('max residual',max(r['energy_residual_W'] for r in rows),'max drift',max(r['cycle_drift_K'] for r in rows),flush=True)
    assert collector(20,20,Config())[:4]==(0.,0.,0.,0.)
    assert water_heat(40,0,1,Config(ua=400))==water_heat(40,1,0,Config(ua=400))==0
    assert water_heat(40,1,.01,Config())==0
    assert collector(160,25,Config(loss=2))[3]<collector(160,25,Config(loss=1))[3]
    assert collector(160,25,Config(loss=2))[2]<collector(160,25,Config(loss=1))[2]
    refs=[simulate(replace(b,legacy=True)) for b in bases]
    path=Path(__file__).parent/'results'/'l09_results.csv'
    if not path.exists(): path=Path(__file__).with_name('l09_reference.csv')
    with path.open(newline='') as f: prior=list(csv.DictReader(f))
    for r in refs:
        name={'electric':'electric_reference','heating':'heating_reference','storage_split':'heating_storage_split'}[r['design']]
        old=next(v for v in prior if v['case']==name and v['policy']=='1.2' and v['converter']=='ideal')
        for key,value in [('dc_Wh',1000*float(old['dc_kWh'])),('rad_kWh',float(old['rad_kWh'])),('backup_kWh',float(old['backup_kWh']))]:
            assert abs(r[key]-value)<=max(1e-6,.002*abs(value)), (name,key,r[key],value)
        print('legacy regression',r['design'],r['dc_Wh'],r['rad_kWh'],r['backup_kWh'],flush=True)
    picks=[max(good,key=lambda r:r[k]) for k in ('dc_Wh','dhw_kWh','savings_COP1_USD','savings_COP3_USD')]+[min(good,key=lambda r:r['overheat_degree_h'])]
    picks += [next(r for r in good if r['design']=='heating' and r['emitter']==e and r['ua']==0 and r['loss']==1 and r['interzone']==100) for e in ('cast_iron','baseboard')]
    chosen={Config(**{k:r[k] for k in asdict(Config())}):r for r in picks}
    for c,r in chosen.items():
        fine=simulate(c,60)
        errs={k:abs(fine[k]-r[k])/max(abs(fine[k]),1e-9) for k in ('dc_Wh','rad_kWh','dhw_kWh','backup_kWh')}
        print('refine',c,errs,flush=True);assert max(errs.values())<.02
    assert not rejected

if __name__=='__main__':main()

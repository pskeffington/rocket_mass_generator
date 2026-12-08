"""ML02 pilot: grouped periodic-day simulations; not hardware training data."""
import csv
import hashlib
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from pathlib import Path
import numpy as np
from scipy.stats import qmc
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import optimize_l10 as s

SEED=20261207
REV='e09fa4955f235b66b1adefcb0216496373a36d1f18012f2c8f15133da9639fe1'
VARIANTS=('heater','ci','bb','ci_dhw','bb_dhw','ci_buffer','bb_buffer','ci_reservoir','bb_reservoir')
OUT=Path(__file__).parent

def validate(c):
    assert c.emitter in ('cast_iron','baseboard') and c.hx_mode in ('finite','reservoir') and not c.legacy
    bounds={'modules':(0,20),'source_R':(.06,.2),'ratio':(.8,1.6),'emitter_scale':(.7,1.3),'emitter_capacity':(.03,.09),'buffer_capacity':(0,.2),'ua':(0,400),'loss':(.8,2.2),'interzone':(100,200),'masonry_capacity':(.5,1.),'masonry_g':(37.5,75),'outside':(-10,5),'inlet':(5,15),'draw_gpm':(.5,1.5),'film_fraction':(.2,.8)}
    for k,(a,b) in bounds.items():assert np.isfinite(getattr(c,k)) and a<=getattr(c,k)<=b,k
    assert c.modules==0 or 8<=c.modules<=20
    assert c.modules or (c.ua==0 and c.buffer_capacity==0)
    assert c.hx_mode!='reservoir' or (c.ua>0 and c.buffer_capacity>0)


def cases():
    d=qmc.scale(qmc.LatinHypercube(7,seed=SEED).random(6),[8,.06,.8,.7,.8,.5,37.5],[20,.16,1.6,1.3,2.2,1.,75])
    v=qmc.scale(qmc.LatinHypercube(5,seed=SEED+1).random(6),[-10,5,.5,100,.2],[5,15,1.5,200,.8])
    # Disjoint families on both axes, fixed before simulation; off-diagonal unused.
    splits={'train':(range(3),range(3)),'validation':(range(3,4),range(3,4)),'test':(range(4,6),range(4,6))}
    for part,(ds,ss) in splits.items():
        for i in ds:
            n,rs,ratio,scale,loss,cm,gm=map(float,d[i])
            for j in ss:
                outside,inlet,draw,inter,film=map(float,v[j])
                base=s.Config(design=f'd{i}',modules=round(n),source_R=rs,ratio=ratio,emitter_scale=scale,loss=loss,masonry_capacity=cm,masonry_g=gm,split=bool(j%2),outside=outside,inlet=inlet,draw_gpm=draw,interzone=inter,film_fraction=film)
                for variant in VARIANTS:
                    c=replace(base,modules=0) if variant=='heater' else replace(base,emitter='baseboard' if variant.startswith('bb') else 'cast_iron',emitter_capacity=.03 if variant.startswith('bb') else .09,ua=400. if '_' in variant else 0.,buffer_capacity=.2 if variant.endswith(('buffer','reservoir')) else 0.,hx_mode='reservoir' if variant.endswith('reservoir') else 'finite')
                    validate(c)
                    yield (part,i,j,variant,c)


def run(job):
    part,i,j,variant,c=job
    identity=dict(schema_version=1,run_id=f'd{i}-s{j}-{variant}',design_id=i,scenario_id=j,split_group=part,variant=variant,solver_base_revision=REV,seed=SEED)
    inputs=asdict(c); identity['input_hash']=hashlib.sha256(json.dumps(inputs,sort_keys=True).encode()).hexdigest()
    try:
        r=s.simulate(c)
        assert abs(r['fuel_kWh']/s.t.FUEL_DAY-1)<.001
        assert np.isfinite([r[k] for k in ('dc_Wh','rad_kWh','dhw_kWh','backup_kWh','peak_supply_C','mean_flow_L_min')]).all()
        assert (c.ua!=0 or r['dhw_kWh']==0) and (c.modules!=0 or r['dc_Wh']==0)
        return dict(**identity,**r,status='accepted' if r['screen_pass'] else 'outside_screen',rejection_reason='')
    except (ValueError,AssertionError,RuntimeError) as exc:
        return dict(**identity,**inputs,status='failed',rejection_reason=repr(exc))


def main():
    jobs=list(cases())
    assert len(jobs)==126
    with ProcessPoolExecutor(max_workers=4) as pool:rows=list(pool.map(run,jobs))
    assert len({r['run_id'] for r in rows})==len(jobs)
    for axis in ('design_id','scenario_id'):
        sets=[{r[axis] for r in rows if r['split_group']==p} for p in ('train','validation','test')]
        assert all(not a&b for i,a in enumerate(sets) for b in sets[i+1:])
    controls={(r['design_id'],r['scenario_id']):r for r in rows if r['variant']=='heater' and r['status']=='accepted'}
    for r in rows:
        key=(r['design_id'],r['scenario_id']);r['counterfactual_id']=f'd{key[0]}-s{key[1]}-heater'
        b=controls.get(key)
        if b is not None and r['status']!='failed':
            assert abs(r['fuel_kWh']-b['fuel_kWh'])<1e-9 and abs(r['draw_gal']-b['draw_gal'])<1e-9
            r['space_displaced_kWh']=b['backup_kWh']-r['backup_kWh']
            r['dhw_displaced_kWh']=r['dhw_kWh']
        r['output_hash']=hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()
    # Repeat one training case without changing the split or inspecting test error.
    repeat=run(jobs[1]); original=rows[1]
    for k in ('dc_Wh','rad_kWh','dhw_kWh','backup_kWh'):assert repeat[k]==original[k]
    # Old L10 default is unchanged; compare one archived nominal reference.
    r=s.simulate(s.Config()); assert abs(r['dc_Wh']-49.32662)<.0001 and abs(r['rad_kWh']-4.90747)<.0001
    assert s.water_heat(40,0,.05,s.Config(ua=400))==0
    assert s.water_heat(40,0,.05,s.Config(ua=400,hx_mode='reservoir'))>0
    fields=list(dict.fromkeys(k for r in rows for k in r))
    out=OUT/'ml02_pilot.csv'
    with out.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    good=[r for r in rows if r['status']=='accepted']
    m=dict(seed=SEED,attempted=len(rows),statuses=dict(Counter(r['status'] for r in rows)),partitions=dict(Counter(r['split_group'] for r in rows)),accepted_partitions=dict(Counter(r['split_group'] for r in good)),controls=len(controls),solver_base_revision=REV,dataset_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),max_energy_residual_W=max(r['energy_residual_W'] for r in good),max_cycle_drift_K=max(r['cycle_drift_K'] for r in good))
    (OUT/'ml02_manifest.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m,indent=2),flush=True)
    # Record training-only structural comparisons; no evaluation-set model selection.
    train=[r for r in good if r['split_group']=='train']
    for variant in VARIANTS:
        vals=[r['dhw_kWh'] for r in train if r['variant']==variant]
        if vals:print(variant,len(vals),round(float(np.mean(vals)),6),flush=True)
    assert len(controls)==14 and all('space_displaced_kWh' in r for r in good)

if __name__=='__main__':main()

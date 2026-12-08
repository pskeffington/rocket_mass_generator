"""ML02-S: grouped synthetic periodic-day data, not physical validation."""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from itertools import product
from pathlib import Path
import numpy as np
from scipy.stats import qmc
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import optimize_l10 as s

SEED=20261208
REV='308449d699d2d8c0b0cc372a63094da46dcb43bea72891cce8842811fc11c478'
OUT=Path(__file__).resolve().parent
DN=['modules','source_R','ratio','emitter_scale','loss','masonry_capacity','masonry_g','capacity_factor']
SN=['outside','inlet','draw_gpm','interzone','film_fraction']
DL=[8,.03,.8,.6,.8,.5,37.5,.8]; DH=[20,.16,1.6,1.5,2.2,1.,75.,1.2]
SL=[-10,5,.5,100,.2]; SH=[5,15,1.5,200,.8]
PARTS={'train':(range(6),range(6)),'validation':(range(6,9),range(6,9)), 'test_joint':(range(9,12),range(9,12)), 'test_design':(range(9,12),range(2)), 'test_scenario':(range(2),range(9,12))}
OPTIONAL={(0,0),(1,1),(2,2),(6,6),(9,9)}
UNITS=dict(source_R='K/W',ratio='1',emitter_scale='1',loss='1',masonry_capacity='kWh/K',masonry_g='W/K',capacity_factor='1',emitter_capacity='kWh/K',buffer_capacity='kWh/K',ua='W/K',outside='degC',inlet='degC',draw_gpm='US gal/min',interzone='W/K',film_fraction='1',dt='s',fuel_kWh='kWh/day',draw_gal='US gal/day',dc_Wh='Wh/day',rad_kWh='kWh/day',dhw_kWh='kWh/day',backup_kWh='kWh/day',mean_basement_C='degC',peak_basement_C='degC',overheat_degree_h='K h/day',peak_supply_C='degC',peak_input_W='W',mean_flow_L_min='L/min',peak_flow_L_min='L/min',envelope_kWh='kWh/day',cycle_drift_K='K',energy_residual_W='W',space_displaced_kWh='kWh/day',dhw_displaced_kWh='kWh/day')

def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,allow_nan=False).encode()).hexdigest()

def jobs():
    d=qmc.scale(qmc.LatinHypercube(8,seed=SEED).random(12),DL,DH)
    v=qmc.scale(qmc.LatinHypercube(5,seed=SEED+1).random(12),SL,SH)
    for part,(ds,ss) in PARTS.items():
        for i,j in product(ds,ss):
            design=dict(zip(DN,map(float,d[i])));scenario=dict(zip(SN,map(float,v[j])))
            factor=design.pop('capacity_factor');design['modules']=round(design['modules'])
            base=s.Config(design=f'd{i}',**design,**scenario,split=bool(j%2))
            variants=[('heater',replace(base,modules=0))]
            for emitter,short,cap in [('cast_iron','ci',.09),('baseboard','bb',.03)]:
                core=replace(base,emitter=emitter,emitter_capacity=cap*base.emitter_scale*factor)
                variants.append((short,core))
                if (i,j) in OPTIONAL:
                    for ua,buf in product((100.,400.),(0.,.2)):
                        variants.append((f'{short}_finite_{int(ua)}_{buf}',replace(core,ua=ua,buffer_capacity=buf)))
                        if buf:variants.append((f'{short}_reservoir_{int(ua)}_{buf}',replace(core,ua=ua,buffer_capacity=buf,hx_mode='reservoir')))
            for name,c in variants:
                assert all(lo<=val<=hi for lo,val,hi in zip(DL,d[i],DH))
                assert all(lo<=val<=hi for lo,val,hi in zip(SL,v[j],SH))
                assert .014<=c.emitter_capacity<=.1620000001 and (not c.ua or c.modules>0)
                yield part,i,j,name,factor,c

def run(job,dt=120):
    part,i,j,name,factor,c=job;inputs=asdict(c)
    row=dict(schema_version=2,run_id=f'd{i}-s{j}-{name}',design_id=i,scenario_id=j,split_group=part,variant=name,capacity_factor=factor,solver_revision=REV,seed=SEED,input_hash=digest(dict(inputs,dt=dt)))
    try:
        m=s.simulate(c,dt)
        assert np.isfinite([m[k] for k in ('dc_Wh','backup_kWh','rad_kWh','dhw_kWh','peak_supply_C','mean_flow_L_min')]).all()
        assert (c.ua!=0 or m['dhw_kWh']==0) and (c.modules!=0 or m['dc_Wh']==0)
        return dict(row,**m,status='accepted' if m['screen_pass'] else 'outside_screen',rejection_reason='' if m['screen_pass'] else 'L10 numerical screen')
    except (ValueError,AssertionError,RuntimeError) as exc:
        return dict(row,**inputs,dt=dt,status='failed',rejection_reason=repr(exc))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--batch",type=int,default=None)
    parser.add_argument("--batch-size",type=int,default=18)
    parser.add_argument("--finalize",action="store_true")
    args=parser.parse_args()
    assert args.batch_size>0 and not (args.batch is not None and args.finalize)
    cases=list(jobs());assert len(cases)==258
    assert len({(i,j,name) for _,i,j,name,_,_ in cases})==len(cases)
    pairs={p:{(i,j) for part,i,j,*_ in cases if part==p} for p in PARTS}
    assert all(not a&b for i,a in enumerate(pairs.values()) for b in list(pairs.values())[i+1:])
    for axis in (0,1):
        groups=[{pair[axis] for pair in pairs[p]} for p in ('train','validation','test_joint')]
        assert all(not a&b for i,a in enumerate(groups) for b in groups[i+1:])
    assert {i for i,j in pairs['test_design']}.isdisjoint({i for i,j in pairs['train']})
    assert {j for i,j in pairs['test_scenario']}.isdisjoint({j for i,j in pairs['train']})
    split=[dict(run_id=f'd{i}-s{j}-{name}',split_group=p,design_id=i,scenario_id=j,input_hash=digest(dict(asdict(c),dt=120))) for p,i,j,name,_,c in cases]
    split_path=OUT/'ml02s_splits.json';split_text=json.dumps(split,indent=2)+'\n'
    if split_path.exists():assert split_path.read_text()==split_text
    else:split_path.write_text(split_text)
    chunk_dir=OUT/'ml02s_chunks';chunk_dir.mkdir(exist_ok=True)
    batches=[cases[i:i+args.batch_size] for i in range(0,len(cases),args.batch_size)]
    def read_batch(i):
        p=chunk_dir/f'{args.batch_size}-{i:03d}.json';chunk=json.loads(p.read_text())
        assert [r['input_hash'] for r in chunk]==[digest(dict(asdict(c),dt=120)) for *_,c in batches[i]]
        assert [r['run_id'] for r in chunk]==[f'd{d}-s{j}-{name}' for _,d,j,name,_,_ in batches[i]]
        return chunk
    def execute_batch(i):
        p=chunk_dir/f'{args.batch_size}-{i:03d}.json'
        if not p.exists():
            with ProcessPoolExecutor(max_workers=4) as pool:chunk=list(pool.map(run,batches[i]))
            temp=p.with_suffix('.tmp');temp.write_text(json.dumps(chunk,allow_nan=False));temp.replace(p)
        chunk=read_batch(i);print('batch',i,len(chunk),dict(Counter(r['status'] for r in chunk)),flush=True)
    if args.batch is not None:
        assert 0<=args.batch<len(batches);execute_batch(args.batch);return
    if not args.finalize:
        for i in range(len(batches)):execute_batch(i)
    rows=[r for i in range(len(batches)) for r in read_batch(i)]
    controls={(r['design_id'],r['scenario_id']):r for r in rows if r['variant']=='heater' and r['status']=='accepted'}
    assert len(controls)==66
    for r in rows:
        b=controls[r['design_id'],r['scenario_id']];r['counterfactual_id']=b['run_id']
        if r['status']!='failed':
            assert abs(r['fuel_kWh']-b['fuel_kWh'])<1e-9 and abs(r['draw_gal']-b['draw_gal'])<1e-9
            r['space_displaced_kWh']=b['backup_kWh']-r['backup_kWh'];r['dhw_displaced_kWh']=r['dhw_kWh']
        r['output_hash']=digest(r)
    fields=list(dict.fromkeys(k for r in rows for k in r));out=OUT/'ml02s_dataset.csv'
    for path,items in [(out,rows),(OUT/'ml02s_rejected.csv',[r for r in rows if r['status']!='accepted'])]:
        with path.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(items)
    checks=[c for c in cases if (c[1],c[2],c[3]) in {(0,0,'ci'),(1,1,'bb'),(2,2,'ci_finite_400_0.2'),(0,0,'bb_reservoir_100_0.2')}];assert len(checks)==4
    errors=[]
    for c in checks:
        old=next(r for r in rows if r['run_id']==f'd{c[1]}-s{c[2]}-{c[3]}');fine=run(c,60)
        assert old['status']==fine['status']=='accepted'
        e={k:abs(fine[k]-old[k])/max(abs(fine[k]),floor) for k,floor in [('dc_Wh',1.),('rad_kWh',.01),('backup_kWh',.01),('dhw_kWh',.01)]}
        errors.append(dict(run_id=old['run_id'],relative_error={k:float(v) for k,v in e.items()},passed=bool(max(e.values())<.02)))
    balanced=s.Config(design='core',modules=16,source_R=.03,emitter_scale=1.5,masonry_capacity=1.,masonry_g=37.5,split=True,interzone=200.)
    b120=s.simulate(balanced);b60=s.simulate(balanced,60)
    assert abs(b120['dc_Wh']-64.158565)<.0001
    e={k:abs(b60[k]-b120[k])/max(abs(b60[k]),1e-8) for k in ('dc_Wh','rad_kWh','backup_kWh')}
    errors.append(dict(run_id='L10-CORE-R-balanced',relative_error={k:float(v) for k,v in e.items()},passed=bool(max(e.values())<.02)))
    repeat=run(checks[0]);old=next(r for r in rows if r['run_id']==repeat['run_id'])
    assert all(repeat[k]==old[k] for k in ('dc_Wh','rad_kWh','backup_kWh','dhw_kWh'))
    good=[r for r in rows if r['status']=='accepted']
    m=dict(seed=SEED,solver_revision=REV,attempted=len(rows),statuses=dict(Counter(r['status'] for r in rows)),partitions=dict(Counter(r['split_group'] for r in rows)),accepted_partitions=dict(Counter(r['split_group'] for r in good)),pairs={p:len(v) for p,v in pairs.items()},controls=len(controls),core_rows=sum(r['variant'] in ('heater','ci','bb') for r in rows),optional_rows=sum(r['variant'] not in ('heater','ci','bb') for r in rows),dataset_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),split_sha256=hashlib.sha256((OUT/'ml02s_splits.json').read_bytes()).hexdigest(),units=UNITS,refinement=errors,max_energy_residual_W=max(r['energy_residual_W'] for r in good),max_cycle_drift_K=max(r['cycle_drift_K'] for r in good))
    (OUT/'ml02s_manifest.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m,indent=2),flush=True)
    assert all(e['passed'] for e in errors)

if __name__=='__main__':main()

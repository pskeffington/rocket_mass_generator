"""ML01: synthetic steady thermal surrogate, not a design/safety tool."""
import csv
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.stats import qmc
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupShuffleSplit
from rocket_chp_model import ALPHA, RI, K, CP, CONVERTER, RAD

SEED=20261207
FEATURES=['baseboard','dhw','source_C','room_C','source_R','modules','ratio','emitter_scale','loss_multiplier','inlet_C','draw_L_min','UA_W_K']
TARGETS=['net_W','space_W','dhw_W','flow_L_min','supply_C']
C_BB=580/1.15*.293071/(115/1.8)**1.4
OUT=Path(__file__).parent

def physics(v):
    bb,dhw,source,room,rs,n,m,scale,loss,tin,draw,ua=v
    c,e=(C_BB*60*scale,1.4) if bb else (RAD*13*scale,1.3)
    g=ALPHA/(RI*(1+m)); coeff=9.81*3*.00035*60000/CP
    def state(f):
        q=loss*(60*f*f+40*f**3)/coeff
        cflow=f*992*CP/60000
        delta=q/cflow if f else 0.
        cd=draw*CP/60 if dhw else 0.
        cmin=min(cd,cflow); u=cmin*(-np.expm1(-ua/cmin)) if cmin>0 else 0.
        def sinks(tm):
            rad=c*np.sign(tm-room)*abs(tm-room)**e
            water=u*max(0.,min(tm,49.)-tin)
            return rad,water
        tm=brentq(lambda tm:sum(sinks(tm))-q,min(room,tin)-1,source+100,xtol=1e-10)
        ts=tm+delta/2;tr=tm-delta/2;tc=ts+.02*q
        a=n*(K+ALPHA*(tc+273.15)*g);b=n*.5*g*g*RI
        dt=2*q/(a+np.sqrt(a*a+4*b*q));th=tc+dt
        p=n*g*g*RI*m*dt*dt;rad,water=sinks(tm)
        return th+rs*(q+p)-source,p,rad,water,ts,tr,th,tc,q
    upper=brentq(lambda f:loss*(60*f*f+40*f**3)/coeff-(source-min(room,tin))/rs,0,20)
    f=brentq(lambda f:state(f)[0],0,upper,xtol=1e-10)
    err,p,rad,water,ts,tr,th,tc,q=state(f)
    assert abs(err)<1e-5 and abs(q-rad-water)<1e-5
    assert source>=th>=tc>=ts>=tr and f>0 and p>=0
    assert p/(q+p)<=1-(tc+273.15)/(th+273.15)+1e-12
    return [CONVERTER*p,rad,water,f,ts],q+p<=1000 and ts<=80

def dataset():
    # Common latent design groups across emitter and DHW variants; never split siblings.
    x=qmc.LatinHypercube(d=10,seed=SEED).random(512)
    lo=[110,18,.06,4,.8,.5,.7,5, .5,50]
    hi=[210,23,.20,20,1.6,1.5,2.5,18,6,400]
    x=qmc.scale(x,lo,hi);x[:,3]=np.rint(x[:,3])
    rows=[];failures=[]
    for i,v in enumerate(x):
        for bb in (0,1):
            for dhw in (0,1):
                a=[bb,dhw,*v]
                if not dhw:a[-2:]=[0.,0.]
                try:y,screen=physics(a)
                except (ValueError,AssertionError) as exc:
                    failures.append([i,bb,dhw,type(exc).__name__]);continue
                rows.append([i,*a,*y,int(screen)])
    return rows,failures

def main():
    rows,failures=dataset();arr=np.array(rows);x=arr[:,1:13];y=arr[:,13:18];groups=arr[:,0]
    train,test=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=SEED).split(x,y,groups))
    assert not set(groups[train]) & set(groups[test])
    metrics=[];predictions=[]
    for name,model in [('ridge',make_pipeline(StandardScaler(),Ridge(alpha=1.))),('extra_trees',ExtraTreesRegressor(n_estimators=256,min_samples_leaf=2,random_state=SEED,n_jobs=4))]:
        model.fit(x[train],y[train]);p=model.predict(x[test]);p[x[test,1]==0,2]=0
        p[:,[0,2,3]]=np.maximum(p[:,[0,2,3]],0.)
        for subset,mask in [('all',np.ones(len(test),dtype=bool)),('cast_iron',x[test,0]==0),('baseboard',x[test,0]==1),('dhw_on',x[test,1]==1)]:
            for j,target in enumerate(TARGETS):
                actual=y[test][mask,j];estimated=p[mask,j];err=estimated-actual
                metrics.append(dict(model=name,subset=subset,target=target,n=len(actual),MAE=float(np.mean(abs(err))),RMSE=float(np.sqrt(np.mean(err**2))),p95_abs=float(np.quantile(abs(err),.95)),R2=float(1-np.sum(err**2)/np.sum((actual-actual.mean())**2)) if np.ptp(actual)>0 else None))
        if name=='extra_trees':
            for k,i in enumerate(test):predictions.append([int(groups[i]),*x[i,:2],*y[i],*p[k]])
    def write(path,header,data):
        with (OUT/path).open('w',newline='') as f:w=csv.writer(f);w.writerow(header);w.writerows(data)
    write('ml01_synthetic.csv',['group',*FEATURES,*TARGETS,'screen_pass','split'],[r+['test' if i in set(test) else 'train'] for i,r in enumerate(rows)])
    write('ml01_predictions.csv',['group','baseboard','dhw',*['true_'+k for k in TARGETS],*['pred_'+k for k in TARGETS]],predictions)
    info=dict(seed=SEED,attempted=2048,solved=len(rows),screen_pass=int(arr[:,-1].sum()),train=len(train),test=len(test),train_groups=len(set(groups[train])),test_groups=len(set(groups[test])),failures=failures,metrics=metrics)
    (OUT/'ml01_metrics.json').write_text(json.dumps(info,indent=2)+'\n')
    print(json.dumps({k:v for k,v in info.items() if k!='metrics' and k!='failures'},indent=2));print('failure count',len(failures));print('all metrics',*[m for m in metrics if m['subset']=='all'],sep='\n')
if __name__=='__main__':main()

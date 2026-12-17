"""Rebuild stream IDs and masks, then replay three cases against the released outcomes."""
import json
import sys
from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import run_phase2_suite as r
import numpy as np


def main():
    ref = ROOT/'reference'
    m = json.loads((ref/'phase2_core_per_seed.manifest.json').read_text('utf-8'))
    for name,sha in m['files'].items():
        with (ROOT/name).open('rb') as f:
            actual=hashlib.file_digest(f,'sha256').hexdigest()
        if actual!=sha:
            if name.endswith('.npz'):
                print('BGE archive differs from reference. Comparing outcomes with the locally generated embeddings.')
            else:
                raise ValueError('Unexpected input digest: '+name)
    core=r.import_core(ROOT)
    cfg=r.read_json(ROOT/'docs/frozen_phase2_config.json')
    r.validate_config(cfg)
    data=r.load_dataset(ROOT,core,cfg)
    r._WORKER['config']=cfg
    rows={(a['method'],a['scenario'],a['seed']):a for a in map(json.loads,(ref/'phase2_core_per_seed.jsonl').read_text('utf-8').splitlines())}
    counts=[]
    for seed in r.SEEDS:
        a,b=[r.make_group(data,seed,g) for g in ('A','B')]
        families=data.families[b.base_idx][1500:]
        counts.append(int(np.isin(families,r.RARE_FAMS).sum()))
        for group,obj in [('A',a),('B',b)]:
            warm_hash=r.ids_digest(data.sample_ids[obj.warm_idx])
            base_hash=r.ids_digest(data.sample_ids[obj.base_idx])
            mix_hash=r.ids_digest(data.sample_ids[obj.mix_idx]) if group=='A' else None
            for key,row in rows.items():
                if key[2]!=seed or row['scenario_group']!=group:
                    continue
                stream_hash=mix_hash if row['scenario']=='S0_mix' else base_hash
                if row['warm_ids_sha256']!=warm_hash or row['stream_ids_sha256']!=stream_hash:
                    raise ValueError(f'Stream mismatch {key}')
    print('LT_clean post-onset rare counts:',counts,'mean',np.mean(counts),flush=True)
    r.require(counts==[558,571,569,577,561,550,547,560,571,562],'Unexpected rare-domain counts')
    checks=[('A','S1_sev','RL_Decay_kNN'),('A','S1_sev','GlobalTrig_GlobalDec_matched'),('B','LT_clean','RL_Decay_kNN')]
    seed=201
    mismatch=False
    for group,scenario,method in checks:
        obj=r.make_group(data,seed,group)
        warm,stream=obj.warm_idx,obj.base_idx
        x,X=r.centered_arrays(core,data,warm,stream,centered=True)
        router,_=r.build_router(core,cfg,method,seed,data,warm,x)
        events=[core.DriftEvent(*spec) for spec in r.EVENT_SPECS[scenario]]
        context=r.evaluation_context(data,warm,stream,x,X,events,seed,seed*1000+r.SCENARIO_IDS[scenario],group,cfg)
        result,_=r.run_evaluation(core,router,context)
        target=rows[method,scenario,seed]
        keys=['cum_gap','mean_quality','n_checks','n_triggers']
        if group=='B':
            keys.append('rare_clean_mean_gap')
        err=max(abs(result[k]-target[k]) for k in keys)
        print(scenario,method,seed,'max absolute difference',err,flush=True)
        mismatch |= err>1.e-8
    if mismatch:
        raise SystemExit('Differences from archived outcomes. Verify versions, the cached BGE digest and precision.')


if __name__ == '__main__':
    main()

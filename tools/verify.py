"""Independently rebuild Tables 3, 4 and 5 from recorded rows. No model or network needed."""
from pathlib import Path
from decimal import Decimal
from itertools import product
import json
import hashlib
import argparse
import re
import numpy as np
from scipy.stats import t, ttest_1samp, wilcoxon

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT/'docs/frozen_phase2_config.json').read_text('utf-8'))
SEEDS = list(range(201, 211))
METHOD = dict(zip('BestFixed Cheapest ST GC MC-dev MC-drift SW LC-dev LC-drift GT-m GT-d HR RL DL PB MS'.split(),
    'BestFixed Cheapest Stationary_kNN GlobalClock_kNN ModelClock_kNN_dev ModelClock_kNN_drift SlidingWindow_kNN LocalClock_kNN_dev LocalClock_kNN_drift GlobalTrig_GlobalDec_matched GlobalTrig_GlobalDec_dev LocalTrig_HardReset_kNN RL_Decay_kNN DiscountedLinUCB_Fixed ParetoBanditStyle dLinUCB_MultiSlave'.split(), strict=True))
ORDER = 'S0 S0_mix S1_sev S1_mod S1_unseen S2_seq S3_global Recovery LT_S0 LT_clean LT_drift'.split()
SUB = 'S0 S1_sev S3_global LT_S0 LT_clean'.split()
LOC = CFG['statistical_protocol']['confirmatory_families']['H1_localized_drift_macro']['streams']
TIERS = ['tight_p25','medium_p50','loose_p75']
SEVEN = [METHOD[m] for m in 'ST MC-drift GT-m HR RL DL PB'.split()]
TEX = (ROOT/'paper/sec/5_experiments.tex').read_text('utf-8')


def require(b, message):
    if not b:
        raise ValueError(message)


def read_grid(folder, name, methods, scenarios, tiers=(None,)):
    file = folder/f'{name}_per_seed.jsonl'
    rows = {}
    for line in file.read_text('utf-8').splitlines():
        row = json.loads(line)
        k = (row['method'],row['scenario'],row['seed'],row.get('tier'))
        require(k not in rows, f'Duplicate {name} row {k}')
        require(np.isfinite(row['cum_gap']) and abs(row['oracle_cum_u'] - row['chosen_cum_u'] - row['cum_gap']) < 1e-8,
                f'Utility identity failed for {k}')
        rows[k] = row
    require(set(rows) == set(product(methods, scenarios, SEEDS, tiers)), 'Grid mismatch for '+name)
    print(f'{name}: {len(rows)} distinct records, utility identity OK')
    return rows


def series(rows, label, stream, metric='cum_gap', tier=None):
    return np.array([rows[METHOD.get(label,label),stream,i,tier][metric] for i in SEEDS],float)


def holm(p):
    p = np.asarray(p)
    idx = np.argsort(p)
    out = np.zeros_like(p)
    out[idx] = np.minimum(1., np.maximum.accumulate(p[idx] * np.arange(len(p),0,-1)))
    return out


def table(tag):
    block = TEX.split(r'\label{tab:'+tag+'}',1)[1].split(r'\bottomrule',1)[0]
    parts = block.split(r'\midrule',1)[1]
    clean = re.sub(r'\\(?:midrule|multicolumn[^\n]*)','',parts)
    return [[s.strip() for s in x.split('&')] for x in clean.split(r'\\') if '&' in x]


def compare(number, printed, what):
    token = re.sub(r'\\textbf\{([^}]+)\}', r'\1',printed.strip()).strip('$').replace(r'\mathrm{e}{-','e-').replace('}','')
    dec = Decimal(token)
    tolerance = 0.5 * 10.**dec.as_tuple().exponent
    require(np.isfinite(number) and abs(number-float(dec)) <= tolerance+1e-12,
            f'{what}: {number} does not round to {printed}')


def run(folder):
    if folder.name == 'reference':
        digests=json.loads((ROOT/'docs/archive_sha256.json').read_text('utf-8'))
        for rel, digest in digests.items():
            require(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==digest,'File digest mismatch for '+rel)
    core = read_grid(folder,'phase2_core',METHOD.values(),ORDER)
    ab = read_grid(folder,'phase2_ablations',CFG['ablation_methods'],SUB)
    budget = read_grid(folder,'secondary_budget',SEVEN,['S1_sev','LT_clean'],TIERS)
    mini = read_grid(folder,'secondary_minilm',SEVEN+[METHOD['LC-drift']],SUB)
    for s,i in product(SUB,SEEDS):
        a=ab['RL_Decay_eta5.0',s,i,None]
        b=core[METHOD['RL'],s,i,None]
        for k in ['cum_gap','chosen_cum_u','n_triggers','mean_quality','stream_ids_sha256','warm_ids_sha256']:
            require(a[k]==b[k],f'eta=5 control differs for {s}, {i}, {k}')

    def macro(m):
        return np.mean([series(core,m,s) for s in LOC],axis=0)
    def rare(m):
        return series(core,m,'LT_clean','rare_clean_mean_gap')
    rows=table('main_results')
    require([x[0] for x in rows]==list(METHOD),'Table 3 row labels differ')
    for m,*shown in rows:
        obs = [np.mean(series(core,m,s)) for s in ORDER]+[macro(m).mean(),rare(m).mean()]
        for j,(v,x) in enumerate(zip(obs,shown,strict=True)):
            compare(v,x,f'Table 3 / {m} / {j+1}')
    print('Table 3 OK: 208 numeric cells')
    h1='ST MC-drift LC-drift GT-m GT-d HR DL PB'.split()
    h2='MC-drift GT-m GT-d DL PB'.split()
    gt=['GT-m','GT-d']
    def contrast(m,s):
        return series(core,'RL',s)-series(core,m,s)
    families=[
        [(m,macro('RL')-macro(m)) for m in h1],
        [(m,rare('RL')-rare(m)) for m in h2],
        [(m+', '+sfx,contrast(m,s)) for s,sfx in [('S1_sev','sev'),('S3_global','global')] for m in gt],
        [(m,contrast(m,'S1_sev')-contrast(m,'S3_global')) for m in gt]]
    rows=table('hypotheses')
    j=0
    for family,values in enumerate(families):
        raw=[ttest_1samp(v,0).pvalue for _,v in values]
        adj=holm(raw)
        for (m,v),p,a in zip(values,raw,adj,strict=True):
            label,diff,pt,ph,decision=rows[j]
            require(m.replace('-drift','')==label,'Table 4 label differs: '+label)
            mu,ci=diff.strip('$').split(r'\pm')
            for y,x in [(v.mean(),mu),(v.std(ddof=1)/np.sqrt(10)*t.ppf(.975,9),ci),(p,pt),(a,ph)]:
                compare(y,x,'Table 4 / '+m)
            expect='N' if a>=.05 else ('I' if family==3 else ('W' if v.mean()<0 else 'L'))
            require(decision==expect,'Table 4 decision '+m)
            j+=1
    require(j==len(rows)==19,'Unexpected Table 4 length')
    rank=holm([wilcoxon(v).pvalue for _,v in families[0]])[h1.index('HR')]
    compare(rank,'.059','HR rank sensitivity')
    print(f'Table 4 OK: 19 test rows. H1 RL - ST = {(macro("RL")-macro("ST")).mean():.5f}. H1 RL - HR rank Holm p = {rank:.6f}')
    cols=['RL','GT-m','HR','PB']
    values=[]
    for s,m in [('S1_sev','mean_quality'),('LT_clean','mean_quality'),('LT_clean','rare_clean_mean_gap')]:
        for tier in TIERS:
            values.append([np.mean(series(budget,c,s,m,tier)) for c in cols])
    for s in ['S0','S1_sev','S3_global','LT_clean']:
        values.append([np.mean(series(mini,c,s)) for c in cols])
    values.append([np.mean(series(mini,c,'LT_clean','rare_clean_mean_gap')) for c in cols])
    for i,(calc,row) in enumerate(zip(values,table('robustness'),strict=True)):
        for c,y,x in zip(cols,calc,row[1:],strict=True):
            compare(y,x,f'Table 5 / {i+1} / {c}')
    print('Table 5 OK: 56 numeric cells. All three tables agree within display precision.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fresh',action='store_true',help='Compare newly produced results/ against the paper')
    args=parser.parse_args()
    run(ROOT/('results' if args.fresh else 'reference'))

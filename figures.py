"""Render the three manuscript figures from saved plot data; no models are run."""
from pathlib import Path
import argparse
import csv
import json
import sys
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--data-dir', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--formats', nargs='+', choices=['png', 'pdf'], default=['pdf', 'png'])
args = parser.parse_args()
HERE = args.data_dir.resolve()
FIGURES = args.output.resolve()
if FIGURES.exists():
    parser.error('Output already exists; choose a new directory.')
FIGURES.mkdir(parents=True, exist_ok=False)
METHODS = ['ABCDS', 'LS', 'SRS', 'KernelSHAP', 'UnbiasedKS', 'TMCS', 'ShaplEIG']
GAMES = ['SquareRoot', 'Voting', 'Airport', 'Glove']
COLORS = dict(zip(METHODS, ['#bc193a', '#e58b00', '#008c79', '#8060ad', '#957036', '#7a7f85', '#236db4']))
LABELS = {m: m for m in METHODS}
LABELS['UnbiasedKS'] = 'Unbiased-KS'
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 9,
    'axes.labelsize': 9, 'axes.titlesize': 10, 'axes.titleweight': 'bold',
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.edgecolor': '#87909b', 'axes.linewidth': .65,
    'xtick.labelsize': 8, 'ytick.labelsize': 8,
    'xtick.color': '#333333', 'ytick.color': '#333333',
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'savefig.facecolor': 'white',
})

def read(name):
    with (HERE / name).open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

mae = defaultdict(list)
for r in read('figure_mae_replications.csv'):
    mae[(r['game'], r['method'])].append(float(r['mae']))
# Derive both application panels from the same per-player records as the tables.
from applications.report import frozen_runs
from statistics import fmean
players = defaultdict(list)
truth = {}
for (game, method, rep), est, _, ref in frozen_runs():
    mae[game,method].append(fmean(abs(e-t) for e,t in zip(est,ref)))
    if method in ('ABCDS','LS'):
        for j,(e,t) in enumerate(zip(est,ref)):
            players[game,method,j].append(e)
            truth[game,j]=t
with (Path(__file__).parent/'applications/data/ames_names.csv').open(encoding='utf-8-sig', newline='') as f:
    ames_names = {int(r['player']): r['feature_name'] for r in csv.DictReader(f)}
assert len(mae) == 40 and all(len(v) == 50 for v in mae.values())
assert len(players) == 150 and all(len(v) == 50 for v in players.values())
assert all(min(v) > 0 for v in mae.values())

def save(fig, name):
    for suffix in args.formats:
        metadata = {'CreationDate': None, 'ModDate': None} if suffix == 'pdf' else {}
        fig.savefig(FIGURES / (name + '.' + suffix), dpi=220, bbox_inches='tight', pad_inches=.08, metadata=metadata)
    plt.close(fig)

def style(ax, grid='y'):
    ax.grid(axis=grid, color='#e7ebef', linewidth=.6)
    ax.set_axisbelow(True)

def distributions(ax, game, methods, multiplier=1):
    rng = np.random.default_rng(20261023)
    values = [np.asarray(mae[(game, m)]) * multiplier for m in methods]
    b = ax.boxplot(values, positions=np.arange(len(methods)), widths=.48,
                   showfliers=False, patch_artist=True,
                   medianprops={'color':'#202830', 'linewidth':1},
                   boxprops={'linewidth':.8}, whiskerprops={'linewidth':.7},
                   capprops={'linewidth':.7})
    for patch, method in zip(b['boxes'], methods):
        patch.set_facecolor(COLORS[method]); patch.set_alpha(.12)
        patch.set_edgecolor(COLORS[method])
    for j, (v, m) in enumerate(zip(values, methods)):
        ax.scatter(j+rng.uniform(-.19,.19,len(v)), v, s=9,
                   color=COLORS[m], alpha=.55, linewidths=0, zorder=3)
    ax.set_xticks(range(len(methods)), [LABELS[m] for m in methods], rotation=38, ha='right')
    ax.set_yscale('log')
    ax.set_title(game, loc='left', pad=8)
    style(ax)
    ax.set_xlim(-.65, len(methods)-.35)

# Figure 1: all fifty repetitions remain visible, including large successful errors.
fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.8))
for ax, game in zip(axes.flat, GAMES):
    distributions(ax, game, METHODS)
    ax.set_ylabel('MAE (log scale)')
fig.subplots_adjust(wspace=.29, hspace=.48, bottom=.14, top=.94)
save(fig, 'stage04_mae_distribution')

# Figure S1: top features by absolute frozen Monte Carlo reference contribution.
fig,axes=plt.subplots(2,1,figsize=(7.2,6.0))
feature_selection={}
for ax,game,k,panel,mult in zip(axes,['WDBC','Ames'],[10,15],['(a)','(b)'],[1000,1]):
    ids=sorted([p for g,p in truth if g==game],key=lambda p:(-abs(truth[(game,p)]),p))[:k]
    feature_selection[game]=ids
    x=np.arange(k)
    ax.scatter(x,np.array([truth[(game,p)] for p in ids])*mult,marker='D',s=19,
               color='#252e3b',label='MC reference',zorder=5)
    for method,offset,marker in [('ABCDS',-.19,'o'),('LS',.19,'s')]:
        q=np.asarray([np.quantile(players[(game,method,p)],[.05,.5,.95]) for p in ids])*mult
        ax.errorbar(x+offset,q[:,1],yerr=[q[:,1]-q[:,0],q[:,2]-q[:,1]],
                    fmt=marker,color=COLORS[method],ms=3.3,capsize=2,lw=.8,label=method)
    labels=[f'F{p+1}' for p in ids] if game=='WDBC' else [ames_names[p] for p in ids]
    ax.set_xticks(x,labels,rotation=0 if game=='WDBC' else 49,ha='center' if game=='WDBC' else 'right')
    ax.set_title(f'{panel}  {game}: reference Top-{k} features',loc='left',pad=7)
    ax.set_ylabel(r'Contribution ($\times 10^{-3}$)' if game=='WDBC' else 'Contribution (sale-price units)')
    ax.axhline(0,color='#8e97a5',lw=.7)
    style(ax);ax.set_xlim(-.6,k-.4)
axes[0].legend(loc='upper right',ncol=3,frameon=False,fontsize=8,handletextpad=.5,columnspacing=1.0)
fig.subplots_adjust(left=.11,right=.99,bottom=.2,top=.94,hspace=.42)
save(fig,'stage05_feature_profiles')

# Figure S2: all methods, fixed Monte Carlo references, all fifty repetitions.
fig,axes=plt.subplots(1,2,figsize=(7.2,3.0))
for ax,game,mult in zip(axes,['WDBC','Ames'],[1000,1]):
    distributions(ax,game,METHODS[:-1],mult)
    ax.set_ylabel(r'MAE ($\times 10^{-3}$; log scale)' if game=='WDBC' else 'MAE (log scale)')
fig.subplots_adjust(left=.09,right=.99,bottom=.29,top=.9,wspace=.28)
save(fig,'stage05_real_mae_distributions')

checks={'mae_game_method_cells':len(mae),'replications_per_cell':50,
        'player_cells':len(players),
        'feature_players_zero_based':feature_selection,
        'python':sys.version,'numpy':np.__version__,'matplotlib':matplotlib.__version__,
        'mae_all_points_shown':True,'model_or_oracle_runs':0,
        'summaries':'Median and 5th--95th percentiles for contribution profiles.',
        'figures':sorted(p.name for p in FIGURES.glob('stage*') if p.suffix.lstrip('.') in args.formats)}
(FIGURES/'figure_checks.json').write_text(json.dumps(checks,indent=2))
print('Figure 1 and Figures S1-S2 rebuilt.')

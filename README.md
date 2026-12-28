# Structured Experimental Design for Bayesian Shapley Value Estimation

Computational materials | R36

The archive includes both the study inputs and the recorded results. Once the
Python dependencies are installed, the commands below run offline. There is
no separate dataset download.

1. To reproduce the paper's tables and figures, follow Section 1. This uses
   the archived estimates, reference values and timings. No model fitting is
   required.
2. To rerun an estimator, follow Section 2. The replay starts from the
   supplied study inputs and seed, then compares the new estimates with
   those for the same run in the archive. The archive is left intact.

The game definitions are in `simulations/data/definitions/`, the WDBC split
and Ames model in `applications/data/`, and the MNIST subset, assignments and
labels in `mnist31/data/`. Each study's data directory also contains the
recorded runs. The final table CSVs and figure PDFs are in `published/`.

## 1. Rebuild all displays

Extract the ZIP, open a terminal in the folder containing this README and use
Python 3.12. For display reconstruction only:

    python -m pip install -r requirements-report.txt
    python -B reproduce.py --output rebuilt

Use a new directory for each build. There are no network requests in the
rebuild. To check the supplied SHA-256 hashes alone, run
`python -B reproduce.py --verify-only`. To build only the CSVs, add
`--no-figures` to the rebuild command. No optimizer, model fit, coalition
evaluation or new timing experiment is involved in the display rebuild.

The directory `published/` contains the reference table CSVs and original
figure PDFs. The build checks the tabular results against these CSVs. It
copies the analytical expressions of Table 1, computes the 12 empirical
tables and renders all three figures. The second panel of Table S1 has a
separate CSV. Manuscript captions and typography are supplied by LaTeX.
Different font and PDF libraries may produce different PDF metadata.

| Manuscript | Rebuilt files | Source |
|---|---|---|
| Table 1 | Table_1.csv | Analytical costs in Section 3, not an empirical result |
| Tables 2, 3 | Table_2.csv, Table_3.csv | simulations/ |
| Figure 1 | figures/stage04_mae_distribution.pdf | 1,400 estimates of MAE, seven methods |
| Tables S1–S3 | Table_S1.csv, Table_S1_contrasts.csv, Table_S2.csv, Table_S3.csv | simulations/ |
| Table S4 | Table_S4.csv | applications/data/timing_runs.csv, 23 timed pairs |
| Tables 4, S5–S7 | Table_4.csv, Table_S5.csv, Table_S6.csv, Table_S7.csv | applications/ |
| Figures S1, S2 | figures/stage05_feature_profiles.pdf and figures/stage05_real_mae_distributions.pdf | WDBC and Ames |
| Tables 5, S8 | Table_5.csv, Table_S8.csv | mnist31/ |

There are 2,300 method runs plus 400 matched variant runs. All 50 runs per
method and game are retained. Numeric results come from the recorded runs;
timings are observations on the original system, not predictions for a new
computer. Each study directory documents the estimands, fields and units.

* The four synthetic games use 20 players and 382 evaluations. The two
  variants are Random batches and Initial gamma. ShaplEIG is a simulation
  comparator only. See simulations/README.md and ablation/README.md.
* WDBC and Ames use 30 and 45 features and budgets of 872 and 1,982. The
  processed WDBC split and the fitted Ames forest, baseline and target are in
  applications/data/. High-budget SRS reference vectors are fixed inputs.
* MNIST uses 31 groups, ten allocations, five runs per allocation, six methods
  and a budget of 932. The package includes the processed image subset,
  assignments, clean and altered labels, saved reference blocks and
  estimates. Kendall's tau-b uses all 31 groups. The two five-group counts
  compare with the reference Shapley ranking, not the corruption labels.

## 2. Optional estimator replays

Use `python -m pip install -r requirements.txt` for numerical replays and
reporting. The supplied Python modules do not install themselves. The
experiments used Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. Use the pinned
scikit-learn and pandas versions for the two archived application caches.
Only use the supplied trusted caches; their hashes are checked before loading.

Examples (use new output names):

    python -B engine/replay.py --game SquareRoot --rep 0 --method ABCDS --output runs/root.npz
    python -B engine/replay.py --game WDBC --rep 0 --method LS --output runs/feature.npz
    python -B engine/replay.py --game Ames --rep 0 --method ABCDS --output runs/ames.npz
    python -B ablation/replay.py --game Voting --rep 0
    python -B mnist31/replay.py --method ABCDS --split 0 --rep 0 --output runs/images.npz

The first driver accepts SquareRoot, Voting, Airport, Glove, WDBC and Ames,
with rep 0–49. Methods are ABCDS, LS, SRS, KernelSHAP, UnbiasedKS, TMCS and,
for synthetic games only, ShaplEIG. For MNIST, select an allocation with
`--split` (0–9) and a repetition with `--rep` (0–4); see mnist31/README.md.
Each replay may take appreciable time. Use `--help` for options. The separate
reference calculation in mnist31/replay.py requires 966,954 coalition
evaluations per allocation. It is not needed for the paper rebuild.

The current spectral solver is engine/solver.py with engine/frequency.py;
engine/evaluation.py accounts for the evaluation budget. The older
engine/oracle/ABCDS.py is only the full-inverse timing comparator and an import
dependency of the benchmark functions. The ShaplEIG adapter is the independent
SciPy implementation with the first-success fitting rule described in S5.2.
The native Unbiased-KS uncertainty module uses complementary pairs. MNIST's
src/ contains the study-specific module snapshot; the solver, frequency and
evaluation modules there agree byte for byte with the same files in engine/.

For an optional local run of the benchmark function in S5.5, use:

    python -B engine/replay.py --game Benchmark --dimension 20 --rep 0 --method ABCDS --output runs/spectral.npz
    python -B engine/replay.py --game Benchmark --dimension 20 --rep 0 --method full-inverse --output runs/inverse.npz

Benchmark dimensions are 20, 30 and 45, and rep 0–4 corresponds to seeds
42001–42005. For the four fixed games the full-inverse timing arm uses reps
0 and 1. These commands are portable single-run drivers, not the original
machine-specific parallel dispatch or timing supervisor. The official timing
summary is reconstructed from all 46 recorded times, excluding warm-ups
and coalition evaluation time. Do not substitute single-run times for Table S4.

## 3. Scope and provenance

The numerical modules and processed inputs come from the archived study
materials. The top-level launcher, reporting scripts and individual replay
interfaces are provided for this release. The processed inputs and cached
WDBC/Ames references are the starting point; this package does not re-create
the original raw-data preparation, SRS reference generation or parallel job
scheduler. Platform-specific linear algebra, optimizer tolerances and close
candidate scores can affect new trajectories. The replay drivers expose
differences relative to stored estimates; they do not overwrite the archive.

See THIRD_PARTY_NOTICES.md and the manuscript for data and method credits.


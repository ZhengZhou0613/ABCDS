"""Rebuild the final paper tables and figures from saved observations, without model fitting."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent

def verify():
    files = (ROOT/'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    for line in files:
        expected, rel = line.split('  ',1)
        path = ROOT/rel
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise RuntimeError(f'Missing or modified packaged file: {rel}')
    print(f'Verified {len(files)} packaged files.',flush=True)

def run():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output',type=Path,default=Path('rebuilt'),help='New directory for output.')
    cli.add_argument('--verify-only',action='store_true',help='Only check the package hashes.')
    cli.add_argument('--no-figures',action='store_true',help='Skip Matplotlib and generate tabular results only.')
    opts=cli.parse_args()
    verify()
    if opts.verify_only:
        return
    out=opts.output.resolve()
    if out.exists():
        cli.error('Choose a new output directory; existing files are never replaced.')
    out.parent.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    env.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
    def call(*args):
        subprocess.run([sys.executable,'-B','-X','utf8',*map(str,args)],cwd=ROOT,env=env,check=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage=Path(tmp)/'ready'
        stage.mkdir()
        shutil.copyfile(ROOT/'analytic/Table_1.csv', stage/'Table_1.csv')
        for name in ('simulations','applications','mnist31'):
            call(ROOT/name/'report.py','--output',stage)
        if not opts.no_figures:
            env['MPLCONFIGDIR']=str(Path(tmp)/'mpl')
            call(ROOT/'figures.py','--data-dir',stage,'--output',stage/'figures','--formats','pdf')
        names=[f'Table_{i}' for i in range(1,6)]+[f'Table_S{i}' for i in range(1,9)]+['Table_S1_contrasts']
        for name in names:
            check=ROOT/'published'/f'{name}.csv'
            fresh=stage/f'{name}.csv'
            if not fresh.is_file():
                raise RuntimeError(f'No output for {name}')
            if check.is_file() and check.read_text(encoding='utf-8')!=fresh.read_text(encoding='utf-8'):
                raise RuntimeError(f'Rebuilt table differs from the paper snapshot: {name}')
        if not opts.no_figures and len(list((stage/'figures').glob('*.pdf')))!=3:
            raise RuntimeError('Expected exactly three figure PDFs.')
        stage.rename(out)
    print(f'Wrote the analytical Table 1, twelve empirical tables, and supporting summaries to {out}.')

if __name__=='__main__':
    run()


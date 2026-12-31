#!/usr/bin/env python3
"""Ordered, offline reproduction from the supplied inputs. Fail closed on errors."""
from pathlib import Path
import argparse,subprocess,sys,os,json,time,platform,hashlib,importlib.metadata
ROOT=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--analysis-only',action='store_true',help='Run numerical replication (the default)')
    parser.add_argument('--figures',action='store_true',help='Also regenerate programmatic figures; requires Arial and XeLaTeX')
    args=parser.parse_args()
    if args.analysis_only and args.figures: parser.error('Choose only one mode')
    out=ROOT/'reproduction_run';out.mkdir(exist_ok=True)
    report = {
        'python': sys.version,
        'platform': platform.platform(),
        'dependencies': {},
        'steps': [],
        'scope': 'Offline workbook reconstruction and numerical replication. Causal identification requires separate evidence.',
    }
    report['mode']='analysis-and-figures' if args.figures else 'analysis-only'
    # Preserve non-ASCII source names and log output on Windows and minimal Linux hosts.
    env = dict(os.environ, MPLBACKEND='Agg', PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    base=Path('/usr/share/texlive/texmf-dist')
    if base.exists():
        for k,v in {'TEXINPUTS':'tex','TFMFONTS':'fonts/tfm','T1FONTS':'fonts/type1','TEXFONTMAPS':'fonts/map','ENCFONTS':'fonts/enc','VFFONTS':'fonts/vf'}.items():env[k]=str(base/v)+'//:'+env.get(k,'')
    if (ROOT/'pdflatex.fmt').exists():env['TEXFORMATS']=str(ROOT)+':'+env.get('TEXFORMATS','')
    def run(cmd):
        t = time.monotonic()
        r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True)
        log = out / f'{len(report["steps"])+1:02d}.log'
        log.write_bytes(r.stdout + r.stderr)
        report['steps'].append({'command':cmd,'exit_code':r.returncode,'seconds':round(time.monotonic()-t,3),'log':str(log.relative_to(ROOT))})
        print('PASS' if r.returncode==0 else 'FAIL', ' '.join(cmd),flush=True)
        if r.returncode:raise RuntimeError('Failed command; see '+str(log))
    try:
        # Several research scripts check numerical invariants with assert.
        if not __debug__:
            raise RuntimeError('Run without -O or PYTHONOPTIMIZE so that all checks execute.')
        packages = ['numpy', 'scipy', 'pandas', 'matplotlib', 'xlrd']
        if args.figures:
            packages.append('PyMuPDF')
        for package in packages:
            try:
                report['dependencies'][package] = importlib.metadata.version(package)
            except importlib.metadata.PackageNotFoundError as error:
                raise RuntimeError(
                    f'Missing {package}. Run python -m pip install -r requirements-tested.txt'
                ) from error
        # Check only immutable input hashes. Generated outputs can change.
        provenance = json.loads((ROOT / 'data_provenance.json').read_text(encoding='utf-8'))
        for item in provenance['inputs']:
            f = ROOT / item['path']
            if hashlib.sha256(f.read_bytes()).hexdigest() != item['sha256']:
                raise ValueError(f'Input hash mismatch: {f}')
        report['verified_inputs'] = len(provenance['inputs'])
        run([sys.executable,'replication/build_nhs_aqp_panel.py','--offline'])
        scripts = [
            'verify_models.py',
            'reproduce_nhanes_access_use.py',
            'research_audit_20261124/nhanes_sensitivity.py',
            'research_audit_20261124/nhanes_influence.py',
            'research_audit_20261124/nhanes_tables.py',
            'research_audit_20261124/distribution_stress.py',
            'research_audit_20261124/corner_regression.py',
            'research_audit_20261124/reserved_capacity.py',
            'research_audit_20261124/supply_response.py',
            'replication/audit_nhs_aqp_pretrends.py',
        ]
        for script in scripts:
            run([sys.executable, script])
        nh=json.loads((ROOT/'nhanes_reproduction_results.json').read_text());assert nh['sample_flow']['primary_known_test_recency']==197
        # The stored estimate is beta on the log-odds scale.
        import math
        assert abs(math.exp(nh['primary_adjusted_logit']['beta_recent'])-2.816264656159935)<1e-8
        st=json.loads((ROOT/'research_audit_20261124/distribution_stress_results.json').read_text());assert st['pass'] and st['tested']==1495 and st['sign_failures']==0
        reservation=json.loads((ROOT/'research_audit_20261124/reserved_capacity_results.json').read_text())
        assert reservation['passed'] and reservation['max_finite_difference_error']<1e-7
        report['reservation_validation']={k:reservation[k] for k in ['max_finite_difference_error','max_reference_equilibrium_difference']}
        supply=json.loads((ROOT/'research_audit_20261124/supply_response_results.json').read_text())
        assert supply['passed'] and supply['max_centered_difference_error']<1e-7 and supply['max_right_difference_error']<1e-5
        report['supply_validation']={k:supply[k] for k in ['neutralizing_capacity_response','max_centered_difference_error','max_right_difference_error']}
        influence=json.loads((ROOT/'research_audit_20261124/nhanes_influence_results.json').read_text())
        assert influence['passed'] and influence['n']==197 and influence['summary']['person']['refits']==197 and influence['summary']['masked_psu']['refits']==43
        report['influence_validation']=influence['summary']
        report['numeric_validation']={'n':197,'primary_OR':math.exp(nh['primary_adjusted_logit']['beta_recent']),'stress_tested':st['tested'],'max_errors':st['max_absolute_errors']}
        if args.figures:
            run([sys.executable,'build_visuals.py'])
        report['status']='passed'
    except Exception as e:
        report['status']='failed';report['error']=str(e);raise
    finally:(out/'report.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()

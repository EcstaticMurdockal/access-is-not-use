"""Run the offline baseline against a clean, separate copy of the paper inputs."""
import argparse
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

from replication.clean_reproduction.numeric import compare_file, outputs

ROOT = Path(__file__).resolve().parent
STEPS = (
    ("replication/build_nhs_aqp_panel.py", "--offline"),
    ("verify_models.py",),
    ("replication/surveys/reproduce_nhanes_access_use.py",),
    ("replication/robustness/nhanes_sensitivity.py",),
    ("replication/robustness/nhanes_influence.py",),
    ("replication/robustness/nhanes_tables.py",),
    ("replication/robustness/distribution_stress.py",),
    ("replication/robustness/corner_regression.py",),
    ("replication/robustness/reserved_capacity.py",),
    ("replication/robustness/supply_response.py",),
    ("replication/audit_nhs_aqp_pretrends.py",),
)


def verify_inputs() -> int:
    inputs = json.loads((ROOT / "data/provenance.json").read_bytes())["inputs"]
    if not inputs or len({item["path"] for item in inputs}) != len(inputs):
        raise ValueError("Missing or duplicate ledger entries")
    for item in inputs:
        path = ROOT / item["path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError(f"Input hash mismatch at {path}")
    return len(inputs)


def stage(work: Path, expected: list[str]):
    """Never seed a run with the outputs it must produce."""
    manifest = json.loads((ROOT / "MANIFEST_SHA256.json").read_bytes())
    for name in [*manifest, "MANIFEST_SHA256.json"]:
        source = ROOT / name
        if not source.resolve().is_relative_to(ROOT) or Path(name).is_absolute() or '..' in Path(name).parts:
            raise ValueError(f"Invalid manifest path {name}")
        if name in expected:
            if hashlib.sha256(source.read_bytes()).hexdigest() != manifest[name]:
                raise ValueError(f"Changed reference output {name}")
            continue
        dest = work / name
        dest.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(source, dest)


def check_results(work: Path) -> dict:
    def read(name):
        return json.loads((work / "replication/robustness" / (name + "_results.json")).read_bytes())

    survey = json.loads((work / "results/reference/nhanes_reproduction_results.json").read_bytes())
    n = survey["sample_flow"]["primary_known_test_recency"]
    odds = math.exp(survey["primary_adjusted_logit"]["beta_recent"])
    assert n == 197 and abs(odds - 2.816264656159935) < 1e-8
    stress, seats = read("distribution_stress"), read("reserved_capacity")
    supply, influence = read("supply_response"), read("nhanes_influence")
    assert stress["pass"] and stress["tested"] == 1495 and stress["sign_failures"] == 0
    assert seats["passed"] and seats["max_finite_difference_error"] < 1e-7
    assert supply["passed"] and supply["max_centered_difference_error"] < 1e-7
    assert supply["max_right_difference_error"] < 1e-5
    assert influence["passed"] and influence["n"] == 197
    assert influence["summary"]["person"]["refits"] == 197
    assert influence["summary"]["masked_psu"]["refits"] == 43
    return {"n": n, "primary_OR": odds, "stress_tested": stress["tested"],
            "max_errors": stress["max_absolute_errors"]}


def reproduce(*, figures=False, extended=False, strict=False, directory=None) -> Path:
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE") not in (None, "", "0"):
        raise RuntimeError("Numerical checks require Python assertions enabled")
    out = (directory or ROOT / "reproduction_run").resolve()
    out.mkdir(parents=True, exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix="run-", dir=out))
    work = run / "work"
    report = {"python": sys.version, "platform": platform.platform(), "steps": [],
              "directory": run.name, "extended": extended, "strict": strict, "status": "failed"}
    try:
        deps = ["numpy", "scipy", "pandas", "matplotlib", "xlrd"]
        report["dependencies"] = {p: importlib.metadata.version(p) for p in deps}
        report["verified_inputs"] = verify_inputs()
        expected = outputs(extended)
        stage(work, expected)
        steps = list(STEPS)
        if figures:
            steps.append(("build_visuals.py",))
        if extended:
            steps.append(("run_finals_replication.py", "--supplement-only"))
        for i, args in enumerate(steps, 1):
            log = run / f"{i:02d}.log"
            start = time.monotonic()
            env = dict(os.environ, MPLBACKEND="Agg", PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
            with log.open("wb") as handle:
                result = subprocess.run([sys.executable, *args], cwd=work, env=env,
                                        stdout=handle, stderr=subprocess.STDOUT)
            report["steps"].append({"command": args, "exit_code": result.returncode,
                                    "seconds": round(time.monotonic()-start, 3), "log": log.name})
            if result.returncode:
                print(log.read_text(errors="replace")[-2200:], file=sys.stderr)
                raise RuntimeError(f"{args[0]} failed. Inspect {log}")
            print("PASS", *args, flush=True)
        report["numeric_validation"] = check_results(work)
        for name in expected:
            compare_file(ROOT / name, work / name, strict)
        report["matched"] = len(expected)
        report["status"] = "passed"
        print(f"Matched {len(expected)} outputs. Results in {work}")
        return work
    except Exception as error:
        report["error"] = str(error)
        raise
    finally:
        content = json.dumps(report, indent=2) + "\n"
        (run / "report.json").write_text(content, encoding="utf-8")
        (out / "report.json").write_text(content, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--analysis-only", action="store_true", help="Offline baseline (default)")
    mode.add_argument("--figures", action="store_true", help="Also build print figures with Arial and XeLaTeX")
    parser.add_argument("--strict", action="store_true", help="Require byte-identical outputs")
    parser.add_argument("--output-dir", type=Path, help="Directory for isolated runs and reports")
    opts = parser.parse_args()
    reproduce(figures=opts.figures, strict=opts.strict, directory=opts.output_dir)

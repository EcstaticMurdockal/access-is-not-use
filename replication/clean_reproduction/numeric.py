"""Compare rebuilt outputs to frozen data, allowing only floating-point roundoff."""
import csv
import json
import math
import re
from itertools import zip_longest
from pathlib import Path

# Tight enough to detect a change in the paper's least significant printed digit.
ATOL = 1e-10
RTOL = 1e-10
# Dividing by a small step amplifies last-bit noise. Each analysis also tests
# its finite differences against the corresponding analytic derivatives.
DIAGNOSTIC_ATOL = 1e-8
DECIMAL = re.compile(r"[+-]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?")


def compare(left, right, where="result"):
    """Exact schema, sequence lengths, counts, labels and booleans."""
    if type(left) is not type(right):
        raise ValueError(f"{where}: type changed")
    if isinstance(left, dict):
        if left.keys() != right.keys():
            raise ValueError(f"{where}: keys changed")
        for key, value in left.items():
            compare(value, right[key], f"{where}.{key}")
    elif isinstance(left, list):
        if len(left) != len(right):
            raise ValueError(f"{where}: length changed")
        for i, (a, b) in enumerate(zip(left, right)):
            compare(a, b, f"{where}[{i}]")
    elif isinstance(left, float):
        diagnostic = any(key in where for key in (
            "_error", ".errors.", "finite_difference", ".witnesses.", "reference_equilibrium_difference",
        ))
        tolerance = DIAGNOSTIC_ATOL if diagnostic else ATOL
        if not (math.isfinite(left) and math.isfinite(right) and
                math.isclose(left, right, abs_tol=tolerance, rel_tol=RTOL)):
            raise ValueError(f"{where}: {left} != {right}")
    elif left != right:
        raise ValueError(f"{where}: {left!r} != {right!r}")


def numeric_cell(value):
    # Keep integer strings (including padded IDs), empty cells and dates exact.
    if DECIMAL.fullmatch(value) and ('.' in value or 'e' in value.lower()):
        return float(value)
    return value


def compare_file(reference: Path, rebuilt: Path, strict=False):
    if reference.read_bytes() == rebuilt.read_bytes():
        return
    if not strict and reference.suffix == ".json":
        return compare(json.loads(reference.read_bytes()), json.loads(rebuilt.read_bytes()), reference.name)
    if not strict and reference.suffix == ".csv":
        with reference.open(encoding="utf-8-sig", newline="") as left, \
                rebuilt.open(encoding="utf-8-sig", newline="") as right:
            for n, (a, b) in enumerate(zip_longest(csv.reader(left), csv.reader(right)), 1):
                label = f"{reference.name} row {n}"
                if a is None or b is None or n == 1:
                    compare(a, b, label)
                elif a != b:
                    compare(list(map(numeric_cell, a)), list(map(numeric_cell, b)), label)
        return
    raise ValueError(f"{reference.name}: bytes differ")


def current_path(name: str) -> str:
    """Map the independent v1.3.1 audit inventory to the reorganized repository."""
    if '/' not in name:
        return 'results/reference/' + name
    return name.replace('research_audit_20261124/', 'replication/robustness/')


def outputs(include_cms=False):
    record = json.loads(Path(__file__).with_name("validation.json").read_bytes())
    keys = record["expected_outputs_sha256"]
    files = [current_path(name) for name in keys["base"]]
    if include_cms:
        files.extend("replication/medicare_spillover_pilot/" + name for name in keys["cms"])
    return files

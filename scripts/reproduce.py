"""Replay frozen research commands without writing to tracked paths."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TASKS = ("flanker", "stroop")
ENKAVI = ("stroop", "simon", "ant_flanker")
DMCC_SHA = "a65d4e57104fcf1d34971cd28662bb9953ce7cbc437a96592582d1bde0047f78"
JSON_ATOL = 1e-10
SIM_DIR = Path("phase3/simulation/rt_synthetic_mechanisms")


def external_path(value: str | Path, root: Path = ROOT) -> Path:
    """Reject the repository or paths within it, including symlink aliases."""
    p = Path(value).expanduser().resolve()
    repository = root.resolve()
    if p == repository or p.is_relative_to(repository):
        raise ValueError(f"Use a directory outside the repository: {p}")
    return p


def check_separate(a: Path, b: Path) -> None:
    if a == b or a.is_relative_to(b) or b.is_relative_to(a):
        raise ValueError("Input and output directories must not overlap")


def digest(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def near_equal(a: Any, b: Any) -> bool:
    """Check recursive JSON equality; allow a fixed absolute float tolerance."""
    if type(a) is not type(b):
        return False
    if isinstance(a, float):
        return math.isclose(a, b, rel_tol=0.0, abs_tol=JSON_ATOL)
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(near_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(near_equal(x, y) for x, y in zip(a, b))
    return a == b


def compare(golden: Path, result: Path) -> str:
    if digest(golden) == digest(result):
        return "byte_identical"
    if result.suffix == ".json" and near_equal(
        json.loads(golden.read_text(encoding="utf-8")), json.loads(result.read_text(encoding="utf-8"))
    ):
        return "numerically_equal_at_1e-10"
    raise ValueError(f"Frozen result mismatch: {golden.name}; inspect before using")


def run(argv: list[str], cwd: Path = ROOT, capture: Path | None = None) -> None:
    env = dict(os.environ, PYTHONUTF8="1", MPLBACKEND="Agg")
    with tempfile.TemporaryDirectory(prefix="rt-mpl-") as cfg:
        env["MPLCONFIGDIR"] = cfg
        args = [sys.executable, "-B", *argv]
        if capture:
            with capture.open("wb") as out:
                subprocess.run(args, cwd=cwd, env=env, stdout=out, check=True)
        else:
            subprocess.run(args, cwd=cwd, env=env, stdout=subprocess.DEVNULL, check=True)


def expected_inputs() -> dict[str, str]:
    from phase2.run import SECONDARY_DIGESTS
    from src.analysis import DIGESTS

    phase2 = json.loads((ROOT / "phase2/results/phase2.json").read_text(encoding="utf-8"))
    out = {f"{t}.csv": DIGESTS[t] for t in ENKAVI}
    out.update(
        {f"{k}.csv": phase2["external"][k]["provenance"]["normalized_sha256"] for k in phase2["external"]}
    )
    out.update({f"{name}.csv": value for name, value in SECONDARY_DIGESTS.items()})
    return {**out, "dmcc_stroop.csv": DMCC_SHA}


def check_inputs(data: Path) -> None:
    for name, expected in expected_inputs().items():
        p = data / name
        if not p.is_file():
            raise ValueError(f"Missing input: {name}; run fetch-inputs if permitted")
        if digest(p) != expected:
            raise ValueError(f"Source digest mismatch: {name}; no fallback selected")
    evidence=json.loads((ROOT / "phase2/results/phase2.json").read_text(encoding="utf-8"))["external"]
    for s in (1, 2):
        for task in TASKS:
            k = f"hedge{s}_{task}"
            m = data / f"{k}.json"
            if not m.is_file():
                raise ValueError(f"Missing provenance sidecar: {m.name}")
            prov=json.loads(m.read_text(encoding="utf-8"))
            recorded=evidence[k]["provenance"]
            if any(prov.get(field)!=recorded.get(field) for field in ("archive_url","content_sha256","normalized_sha256")):
                raise ValueError(f"Provenance sidecar mismatch: {m.name}")


def fetch_inputs(data: Path) -> None:
    from src.analysis import fetch

    if data.exists():
        raise ValueError("Choose a new, nonexistent input directory; nothing was overwritten")
    data.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="rt-fetch-", dir=data.parent) as temp:
        stage = Path(temp) / "checked"
        stage.mkdir()
        for t in ENKAVI:
            fetch(t, stage / f"{t}.csv")
        for s in (1, 2):
            for t in TASKS:
                k = f"hedge{s}_{t}"
                run(["-m", "src.hedge", "--study", str(s), "--task", t, "--out", str(stage / f"{k}.csv")],
                    capture=stage / f"{k}.json")
        run(["-m", "phase2.secondary_source", "--outdir", str(stage)], capture=stage / "sat-manifest.json")
        run(["-m", "phase3.new_stroop_source", "--out", str(stage / "dmcc_stroop.csv")],
            capture=stage / "dmcc-manifest.json")
        check_inputs(stage)
        if data.exists():
            raise ValueError("Destination appeared while fetching; nothing was overwritten")
        stage.rename(data)


def replay(data: Path, out: Path, include_simulation: bool = True) -> dict[str, str]:
    check_separate(data, out)
    check_inputs(data)
    if out.exists() and any(out.iterdir()):
        raise ValueError("Choose a new, empty output directory; nothing was overwritten")
    out.mkdir(parents=True, exist_ok=True)
    command_map = {
        "results/primary.json": ["-m", "src.analysis", "--data", str(data)],
        "results/external_hedge.json": ["-m", "src.external", "--data", str(data),
                                       "--primary", str(out / "results/primary.json")],
        "phase2/results/phase2.json": ["-m", "phase2.run", "--data", str(data), "--secondary",
                                      str(data / "btsrw_standard_flanker.csv"), str(data / "btsrw_standard_stroop.csv")],
        "phase3/results/paired.json": ["-m", "phase3.paired", "--data", str(data)],
        "phase3/results/dmcc.json": ["-m", "phase3.dmcc_check", "--input", str(data / "dmcc_stroop.csv"),
                                    "--normalized-sha256", DMCC_SHA],
    }
    if include_simulation:
        command_map["phase2/results/simulation.json"] = ["-m", "phase2.sim_precision"]
    checks = {}
    for rel, cmd in command_map.items():
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        run([*cmd, "--out", str(dest)])
        checks[rel] = compare(ROOT / rel, dest)
    audit = "phase2/results/independent_audit.json"
    run(["-m", "phase2.audit_sensitivity", "--data", str(data)], capture=out / audit)
    checks[audit] = compare(ROOT / audit, out / audit)
    if include_simulation:
        sim = out / SIM_DIR
        shutil.copytree(ROOT / SIM_DIR, sim, ignore=shutil.ignore_patterns("__pycache__"))
        run(["simulate.py"], cwd=sim)
        run(["extension/run.py"], cwd=sim)
        for rel in ("results.json", "results.csv", "extension/results.json", "extension/results.csv"):
            path = SIM_DIR / rel
            checks[path.as_posix()] = compare(ROOT / path, out / path)
    (out / "replay-verification.json").write_text(json.dumps(checks, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return checks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("fetch-inputs", "check-inputs", "replay"):
        item = sub.add_parser(action)
        item.add_argument("--data", required=True)
        if action == "replay":
            item.add_argument("--out", required=True)
            item.add_argument("--skip-simulation", action="store_true")
    args = parser.parse_args()
    try:
        data = external_path(args.data)
        if args.action == "fetch-inputs":
            fetch_inputs(data)
        elif args.action == "check-inputs":
            check_inputs(data)
        else:
            result = replay(data, external_path(args.out), not args.skip_simulation)
            print(json.dumps(result, indent=2, sort_keys=True))
    except (ValueError, OSError, subprocess.CalledProcessError) as err:
        parser.exit(1, f"Replay stopped: {err}\n")


if __name__ == "__main__":
    main()

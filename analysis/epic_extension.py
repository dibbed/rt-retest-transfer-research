"""Locked EPIC external exploratory check on authorized local source bytes."""
import argparse
import hashlib
import json
import re

import numpy as np
from scipy.io import loadmat
from scipy.stats import trim_mean

from phase3.paired import contrast
from scripts.reproduce import external_path
from analysis.epic_pin import verify_pin
from analysis.epic_fetch import session_map, TASKS, ORDINALS


def scalar(value, allow_missing=False):
    a = np.asarray(value)
    if a.size == 0 and allow_missing:
        return np.nan
    if a.size != 1:
        raise ValueError("Non-scalar trial field")
    return a.item()


def score_matrix(matrix, task):
    expected = {"flanker": (400, 8), "stroop": (432, 10)}[task]
    if matrix.shape != expected:
        raise ValueError(f"{task}: unexpected native dimensions {matrix.shape}")
    groups = {"congruent": [], "incongruent": []}
    for row in matrix:
        if task == "flanker":
            condition = str(scalar(row[0])).lower()
            correct = scalar(row[3])
        else:
            condition = {0: "neutral", 1: "incongruent", 2: "congruent"}.get(scalar(row[2]))
            correct = scalar(row[5])
        if condition not in ("congruent", "incongruent", "neutral") or correct not in (0, 1):
            raise ValueError("Unexpected trial code")
        if condition == "neutral" or correct != 1:
            continue
        rt = float(scalar(row[4], allow_missing=True))*1000
        if np.isfinite(rt) and 200 <= rt <= 2000:
            groups[condition].append(rt)
    c, t = [np.asarray(groups[k]) for k in ("congruent", "incongruent")]
    if min(len(c), len(t)) < 15:
        return None
    return np.array([t.mean()-c.mean(), trim_mean(t, .1)-trim_mean(c, .1)])


def check_manifest(root):
    manifest = json.loads((root/"manifest.json").read_text(encoding="utf-8"))
    verify_pin(manifest)
    workbook = (root/"session_numbering.xlsx").read_bytes()
    if hashlib.sha256(workbook).hexdigest() != manifest["session_mapping_sha256"]:
        raise ValueError("Session workbook digest mismatch")
    mapping = session_map(workbook)
    required = {(p,t,o): f"{p}/{t}/ordinal-{o}.mat"
                for p in mapping for t in TASKS for o in ORDINALS}
    data = {}
    for entry in manifest["files"]:
        path = entry["path"]
        m = re.fullmatch(r"(EPIC\d+)/(flanker|stroop)/ordinal-([2-5])\.mat", path)
        if not m:
            raise ValueError("Unexpected manifest path")
        pid, task, ordinal = m[1], m[2], int(m[3])
        key = (pid, task, ordinal)
        if key not in required or key in data or mapping[pid][task][ordinal] != entry["source_run"]:
            raise ValueError("Duplicate or mismatched mapped session")
        f = (root / path).resolve()
        if not f.is_relative_to(root.resolve()) or f.stat().st_size != entry["size"]:
            raise ValueError("Source path or size mismatch")
        if hashlib.sha256(f.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError("Trial file digest mismatch")
        data[key] = f
    if set(data) != set(required):
        raise ValueError("Incomplete locked run set")
    return mapping, data


def summarize_arrays(panels):
    n = len(panels["flanker"])
    result = {"matched_n": n, "within_person_repeat_variation": {}, "paired_interaction": {}}
    for task, x in panels.items():
        # x: participant, scoring method, ordinal session (2,3,4,5).
        rms = np.sqrt(((x[:,:,1::2]-x[:,:,::2])**2).mean(axis=-1))
        result["within_person_repeat_variation"][task] = {
            "median_arithmetic_rms_ms": float(np.median(rms[:,0])),
            "median_trimmed_rms_ms": float(np.median(rms[:,1])),
            "median_paired_trim_minus_mean_rms_ms": float(np.median(rms[:,1]-rms[:,0])),
            "people_with_lower_trim_rms": int((rms[:,1]<rms[:,0]).sum()),
        }
    for label, sl in (("ordinals_2_3", slice(0,2)), ("ordinals_4_5", slice(2,4))):
        if n < 8:
            result["paired_interaction"][label] = {"status": "insufficient people"}
            continue
        try:
            result["paired_interaction"][label] = contrast(
                panels["flanker"][:,:,sl], panels["stroop"][:,:,sl], boot=10000)
        except ValueError as exc:
            result["paired_interaction"][label] = {"status": "undefined", "reason": str(exc)}
    return result


def run(root):
    mapping, data = check_manifest(root)
    panels = {task: [] for task in TASKS}
    excluded = 0
    for pid in sorted(mapping):
        person = {}
        for task in TASKS:
            seq = [score_matrix(loadmat(data[pid, task, ordinal])["allData"], task)
                   for ordinal in ORDINALS]
            if any(s is None for s in seq):
                break
            person[task] = np.asarray(seq).T
        if set(person) != set(TASKS):
            excluded += 1
            continue
        for task in TASKS:
            panels[task].append(person[task])
    if not panels["flanker"]:
        raise ValueError("No complete four-session paired participants")
    result = summarize_arrays({task: np.array(x) for task, x in panels.items()})
    result.update(source="EPIC, public OSF jk9nb; independent research programme",
                  source_people=len(mapping), excluded_people=excluded,
                  verified_source_files=len(data), selected_ordinals=list(ORDINALS),
                  scope="Exploratory external within-person repeat variation and tiny-n paired ICC",
                  criterion="Not measured in accessible source subset",
                  calendar_lag="Not established; author workbook maps ordinal task sessions to native runs",
                  publication_exclusion="All public people satisfying fixed eligibility; author-exclusion identity not assumed")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args()
    root, output = external_path(args.data), external_path(args.out)
    if output.exists():
        p.error("Choose a new external output path")
    result = run(root)
    with output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

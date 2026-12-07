"""Generate local trial input for the independent WashU DMCC PC50 Stroop check."""
import argparse
import csv
import hashlib
import io
import json
import math
import urllib.request
from collections import Counter
from pathlib import Path

SOURCE = (
    "https://raw.githubusercontent.com/mcfreund/trr/"
    "05b9bc70aff5e02dc3b940bcebdc9f25a9144b35/in/behav/"
    "behavior-and-events_wave12_Stroop.csv"
)
SOURCE_SHA256 = "7e40d9332fb46c0d1459f98ad10425cca3e0fcc7df4aefa6121ec250e4bdc194"
HEADER = ("id", "wave", "resp", "rt", "itemcov_condition")
CONDITIONS = {"Con": "congruent", "InCon": "incongruent"}
ACCURACY = {"1": 1, "0": 0, "no.response": 0, "unintelligible": 0}


def normalize(raw):
    """Use baseline PC50 only, response accuracy, and manually scored RT in seconds."""
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Pinned public source checksum failed")
    rows = csv.DictReader(io.StringIO(raw.decode("latin-1"), newline=""))
    required = {"wave", "session", "run", "subj", "trial.num", "trial.type",
                "pc", "acc.final", "rt"}
    if rows.fieldnames is None or not required <= set(rows.fieldnames):
        raise ValueError("Unexpected DMCC trial schema")
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(HEADER)
    ids = {1: set(), 2: set()}
    source_session_counts, baseline_counts, target_counts, response_counts, cells, invalid_rt = (
        Counter() for _ in range(6)
    )
    keys = set()
    for r in rows:
        try:
            wave = int(r["wave"])
        except (ValueError, TypeError) as err:
            raise ValueError("Invalid source wave code") from err
        if wave not in ids:
            raise ValueError("Unexpected wave in wave12 source")
        source_session_counts[(wave, r["session"])] += 1
        if r["session"] != "bas":
            continue
        baseline_counts[wave] += 1
        if r["pc"] != "PC50":
            continue
        sub = r["subj"]
        if not sub or not r["run"] or not r["trial.num"]:
            raise ValueError("Missing subject/run/trial identifier")
        key = (wave, sub, r["run"], r["trial.num"])
        if key in keys:
            raise ValueError("Duplicate subject-wave-run-trial key")
        keys.add(key)
        condition = CONDITIONS[r["trial.type"]]
        acc_label = r["acc.final"]
        correct = ACCURACY[acc_label]
        seconds = float(r["rt"]) / 1000 if r["rt"].strip().lower() not in {"", "na", "nan"} else math.nan
        if not math.isfinite(seconds) or seconds <= 0:
            invalid_rt[(wave, correct)] += 1
            seconds = math.nan
        writer.writerow((sub, wave, correct, repr(seconds) if math.isfinite(seconds) else "", condition))
        ids[wave].add(sub)
        cells[(wave, sub, condition)] += 1
        target_counts[wave] += 1
        response_counts[acc_label] += 1
    if dict(target_counts) != {1: 1944, 2: 1800} or set(cells.values()) != {36}:
        raise ValueError("Unexpected baseline PC50 trial counts")
    if len(ids[1]) != 27 or len(ids[2]) != 25 or not ids[2] <= ids[1]:
        raise ValueError("Unexpected baseline PC50 subject overlap")
    result = output.getvalue().encode()
    report = {
        "source": SOURCE, "source_sha256": SOURCE_SHA256,
        "normalized_sha256": hashlib.sha256(result).hexdigest(),
        "baseline_rows_by_wave": dict(baseline_counts),
        "invalid_rt_by_wave_correctness": {f"{w}/{c}": n for (w, c), n in sorted(invalid_rt.items())},
        "pc50_rows_by_wave": dict(target_counts),
        "all_source_wave_session_rows": {f"{w}/{s}": n for (w, s), n in source_session_counts.items()},
        "raw_ids_by_wave": {w: len(subs) for w, subs in ids.items()},
        "paired_ids": len(ids[1] & ids[2]),
        "pc50_source_accuracy_codes": dict(response_counts),
        "rt_unit_before": "milliseconds",
        "rt_unit_after": "seconds",
    }
    return result, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--source", type=Path, help="Local byte-identical copy of public source")
    args = parser.parse_args()
    if args.source:
        raw = args.source.read_bytes()
    else:
        with urllib.request.urlopen(SOURCE, timeout=60) as response:
            raw = response.read()
    result, report = normalize(raw)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(result)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

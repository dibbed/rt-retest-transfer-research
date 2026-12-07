"""Replay exploratory extension on the pinned Enkavi holdout; no raw output."""
import argparse
import hashlib
import json

import pandas as pd

from analysis.validation import diagnostics
from scripts.reproduce import external_path
from src.analysis import DIGESTS, SEED, split


def load(data):
    frames = {}
    for task in ("stroop", "simon", "ant_flanker"):
        path = data / (task + ".csv")
        if hashlib.sha256(path.read_bytes()).hexdigest() != DIGESTS[task]:
            raise ValueError(f"{task}: wrong source digest")
        f = pd.read_csv(path, dtype={"id": str})
        if f[["id", "wave", "item", "position"]].isna().any().any():
            raise ValueError(f"{task}: missing source key")
        if f.duplicated(["id", "wave", "item", "position"]).any():
            raise ValueError(f"{task}: duplicate original composite key")
        frames[task] = f
    return frames


def run(data):
    f = load(data)

    def paired_ids(frame):
        return set(frame.loc[frame.wave == 1, "id"]) & set(frame.loc[frame.wave == 2, "id"])

    train, hold = split(paired_ids(f["stroop"]) & paired_ids(f["simon"]), SEED)
    parts = []
    for source, task in (("ant_flanker", "flanker"), ("stroop", "stroop")):
        x = f[source].loc[f[source].id.isin(hold)].copy()
        x = x[x.itemcov_condition.isin(("congruent", "incongruent"))]
        # The source item and position together identify the observation within wave.
        x["trial"] = list(zip(x.item, x.position))
        x["task"] = task
        x["rt_ms"] = x.rt * 1000
        parts.append(x.rename(columns={"resp": "correct", "itemcov_condition": "condition"}))
    result = diagnostics(pd.concat(parts, ignore_index=True))
    result.update(source="Enkavi pinned IRW tables; existing holdout",
                  source_hashes=DIGESTS, source_key="id/wave/item/position within task",
                  raw_source_split_n=len(train), raw_holdout_n=len(hold),
                  interpretation="Retrospective analysis of existing cohort, not independent validation")
    if result["matched_n"] != 60:
        raise ValueError("Frozen cohort size differs")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--out", required=True)
    a = parser.parse_args()
    data, output = external_path(a.data), external_path(a.out)
    if output.exists():
        parser.error("Choose a new external output path")
    result = run(data)
    with output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)


if __name__ == "__main__":
    main()

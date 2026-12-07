"""Normalize the canonical four-week SAT study's standard-instruction trials."""
import argparse
import csv
import hashlib
import io
import json
import urllib.request
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Primary experiment repository https://osf.io/zag7c/; author methods and
# participant-ID matching code https://osf.io/download/mswuz/.
FILES = {
    "flanker": {
        1: ("vjh5y", "3e29e9033a9be437595f9659a3ab892e6ddbd165164f5c59288d123ca949dcea"),
        2: ("b852y", "32822e2d17e8208e174b005d954cac0c7a73c2bb782f7a0fa8d1e117ed91a13d"),
    },
    "stroop": {
        1: ("s4pzy", "2bd7be8bb60eb80876b8383865a4b47fb3ac79246ad20e5296e3dbfbb2796616"),
        2: ("az2pg", "53d8b65dd503a31634ea5cb21327cecfc39b764abe40655b5c22f5e35c12d66f"),
    },
}
EXPECTED_COUNTS = {1: (95040, 55), 2: (81216, 47)}
CONDITIONS = {7: "congruent", 8: "neutral", 9: "incongruent"}
HEADER = ("id", "wave", "resp", "rt", "itemcov_condition")


def read_matrix(raw, wave):
    data = loadmat(io.BytesIO(raw))["AllData"]
    n, n_ids = EXPECTED_COUNTS[wave]
    if data.shape != (n, 4) or np.unique(data[:, 0]).size != n_ids:
        raise ValueError(f"Unexpected Study 1 session {wave} dimensions/participants")
    if not np.all(np.isfinite(data[:, :3])) or not np.all(data[:, :3] == np.trunc(data[:, :3])):
        raise ValueError(f"Invalid identifiers or codes in session {wave}")
    if set(data[:, 1]) != set(range(1, 10)) or set(data[:, 2]) != {0, 1}:
        raise ValueError(f"Unexpected condition or response coding in session {wave}")
    ids = set(map(int, data[:, 0]))
    if min(ids) < 101 or max(ids) > 157:
        raise ValueError(f"Expected unrelabelled canonical IDs in session {wave}")
    selected = data[data[:, 1] >= 7]
    pairs, counts = np.unique(selected[:, :2], axis=0, return_counts=True)
    if len(pairs) != n_ids * 3 or not np.all(counts == 192):
        raise ValueError(f"Unexpected standard-block balance in session {wave}")
    return selected, ids, n


def normalize(task, outdir):
    members, report = {}, {}
    for w, (guid, expected) in FILES[task].items():
        url = f"https://osf.io/download/{guid}/"
        with urllib.request.urlopen(url, timeout=60) as response:
            raw = response.read()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"Canonical source digest changed: {url}")
        rows, ids, raw_n = read_matrix(raw, w)
        members[w] = (rows, ids)
        report[str(w)] = {"source": url, "source_sha256": expected,
                          "raw_rows": raw_n, "standard_rows": len(rows),
                          "raw_ids": len(ids)}
    if not members[2][1] <= members[1][1]:
        raise ValueError("Unexpected unmatched session 2 participant IDs")
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(HEADER)
    for w, (rows, _) in members.items():
        for pid, condition, correct, rt in rows:
            writer.writerow((f"SAT1-P{int(pid)}", w, int(correct),
                             repr(float(rt)) if np.isfinite(rt) else "",
                             CONDITIONS[int(condition)]))
    payload = buffer.getvalue().encode()
    out = outdir / f"btsrw_standard_{task}.csv"
    out.write_bytes(payload)
    return {"task": task, "normalized_sha256": hashlib.sha256(payload).hexdigest(),
            "paired_ids": len(members[1][1] & members[2][1]), "waves": report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    print(json.dumps([normalize(task, args.outdir) for task in FILES], indent=2))


if __name__ == "__main__":
    main()

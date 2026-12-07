"""Read the public Hedge et al. (2018) trial data for local reanalysis only."""
import argparse
import csv
import hashlib
import io
import json
import re
import urllib.request
import zipfile
from pathlib import Path

FOLDERS = {
    (1, "flanker"): "593d95e6b83f690233314a7c",
    (1, "stroop"): "593d96006c613b0229ddd82c",
    (2, "flanker"): "593d66236c613b022adde838",
    (2, "stroop"): "593d664b9ad5a1022d778b06",
}
EXPECTED_MEMBERS = {1: 94, 2: 120}
CONDITIONS = {"0": "congruent", "1": "neutral", "2": "incongruent"}
HEADER = ("id", "wave", "resp", "rt", "itemcov_condition", "position")


def archive_url(study, task):
    return f"https://files.osf.io/v1/resources/cwzds/providers/osfstorage/{FOLDERS[(study, task)]}/?zip="


def decode(raw, study, task, output):
    """Normalize native, header-free six-column files. RT remains seconds."""
    pat = re.compile(rf"Study{study}_P(\d+){task}([12])\.csv", re.I)
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(HEADER)
    seen, pairs, missing_rt, trials = set(), {}, 0, 0
    content_digest = hashlib.sha256()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        members = sorted(i.filename for i in archive.infolist() if not i.is_dir())
        if len(members) != EXPECTED_MEMBERS[study]:
            raise ValueError(f"Unexpected member count: {len(members)}")
        for member in members:
            match = pat.fullmatch(member)
            if not match:
                raise ValueError(f"Unexpected archive member: {member!r}")
            pid, wave = map(int, match.groups())
            if (pid, wave) in seen:
                raise ValueError(f"Duplicate participant/session: {(pid, wave)}")
            seen.add((pid, wave))
            pairs.setdefault(pid, set()).add(wave)
            data = archive.read(member)
            content_digest.update(member.encode() + b"\0" + hashlib.sha256(data).digest())
            rows = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""))
            position = 0
            for line, row in enumerate(rows, 1):
                if not row or all(not x.strip() for x in row):
                    continue
                if len(row) != 6:
                    raise ValueError(f"{member} row {line}: expected six cells")
                _, _, _, condition, correct, rt = (v.strip() for v in row)
                if condition not in CONDITIONS or correct not in {"0", "1"}:
                    raise ValueError(f"{member} row {line}: unknown condition or correctness")
                if rt.lower() in {"", "na", "nan", "null"}:
                    rt = ""
                    missing_rt += 1
                else:
                    float(rt)
                position += 1
                writer.writerow((f"H{study}-P{pid}", wave, correct, rt, CONDITIONS[condition], position))
            if not position:
                raise ValueError(f"Empty participant/session file: {member}")
            trials += position
    return {"archive_members": len(seen), "participants": len(pairs),
            "paired": sum(w == {1, 2} for w in pairs.values()), "trials": trials,
            "missing_rt": missing_rt, "content_sha256": content_digest.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=int, choices=(1, 2), required=True)
    parser.add_argument("--task", choices=("flanker", "stroop"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--archive", type=Path, help="Local copy of the public task archive")
    args = parser.parse_args()
    url = archive_url(args.study, args.task)
    if args.archive:
        raw = args.archive.read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=90) as response:
            raw = response.read()
    out = io.StringIO(newline="")
    info = decode(raw, args.study, args.task, out)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(out.getvalue().encode())
    print(json.dumps({**info, "archive_url": url, "zip_sha256": hashlib.sha256(raw).hexdigest(),
                      "normalized_sha256": hashlib.sha256(out.getvalue().encode()).hexdigest()}, sort_keys=True))


if __name__ == "__main__":
    main()

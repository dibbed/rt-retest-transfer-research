"""Fetch only the locked public EPIC behavioral runs to an external directory.

No survey, demographics, timestamp exports, or other participant files.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import urllib.request

import openpyxl

from scripts.reproduce import external_path
from analysis.epic_pin import read_pin, verify_pin

API = "https://api.osf.io/v2/nodes/jk9nb/files/osfstorage/"
DATA = API + "65148e80b0a33e0299591d77/"
SESSION_URL = "https://osf.io/download/3582v/"
TASKS = {"flanker": ("Flanker", 0), "stroop": ("Stroop", 3)}
ORDINALS = (2, 3, 4, 5)


def request(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()


def listing(url):
    items = []
    while url:
        obj = json.loads(request(url))
        items.extend(obj["data"])
        url = obj.get("links", {}).get("next")
    return items


def related(item):
    return item["relationships"]["files"]["links"]["related"]["href"]


def session_map(raw):
    book = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    out = {}
    for sheet in book:
        if not sheet.title.startswith("subj"):
            raise ValueError("Unexpected session mapping sheet")
        pid = "EPIC" + sheet.title.removeprefix("subj")
        rows = list(sheet.values)
        if tuple(rows[0][:4]) != ("flanker", "go/no-go", "prime-probe", "Stroop"):
            raise ValueError("Unexpected session mapping columns")
        out[pid] = {}
        for task, (_, column) in TASKS.items():
            runs = [r[column] for r in rows[1:] if isinstance(r[column], int)]
            if len(runs) < 5 or len(runs) != len(set(runs)):
                raise ValueError("Ambiguous session numbering")
            out[pid][task] = {ordinal: runs[ordinal-1] for ordinal in ORDINALS}
    if len(out) != 9:
        raise ValueError("Unexpected number of public folders")
    return out


def discover_one(person, mapping):
    pid = person["attributes"]["name"]
    dirs = {x["attributes"]["name"]: x for x in listing(related(person))}
    out = []
    for task, (folder, _) in TASKS.items():
        files = {x["attributes"]["name"]: x for x in listing(related(dirs[folder]))}
        for ordinal, source_run in mapping[pid][task].items():
            f = files[f"run{source_run}.mat"]
            a = f["attributes"]
            out.append({"path": f"{pid}/{task}/ordinal-{ordinal}.mat",
                        "source_run": source_run, "ordinal": ordinal,
                        "url": f["links"]["download"], "size": a["size"],
                        "server_sha256": a.get("extra", {}).get("hashes", {}).get("sha256")})
    return out


def fetch(output):
    output.mkdir(parents=True, exist_ok=True)
    if (output/"manifest.json").exists():
        raise ValueError("Choose a fresh external folder; manifest already exists")
    raw = request(SESSION_URL)
    mapping = session_map(raw)
    people = sorted(listing(DATA), key=lambda x: x["attributes"]["name"])
    if set(x["attributes"]["name"] for x in people) != set(mapping):
        raise ValueError("Workbook and public folder roster differ")
    with ThreadPoolExecutor(4) as pool:
        rows = [r for part in pool.map(lambda x: discover_one(x, mapping), people) for r in part]
    pin = read_pin()
    if hashlib.sha256(raw).hexdigest() != pin["session_mapping_sha256"]:
        raise ValueError("Pinned session workbook differs")
    print(f"Discovered {len(rows)} locked task-session files", flush=True)
    if len(rows) != 72:
        raise ValueError("Unexpected number of locked files")

    def get(row):
        dest = output / row["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        raw = request(row["url"])
        digest = hashlib.sha256(raw).hexdigest()
        if (len(raw) != row["size"] or (row["server_sha256"] and row["server_sha256"] != digest)
                or (row.get("pinned_sha256") and row["pinned_sha256"] != digest)):
            raise ValueError("Source size or hash mismatch")
        with dest.open("xb") as f:
            f.write(raw)
        return {**row, "sha256": digest}

    with ThreadPoolExecutor(6) as pool:
        files = []
        for f in pool.map(get, rows):
            files.append(f)
            if len(files) % 12 == 0:
                print(f"Verified {len(files)}/{len(rows)} files", flush=True)
    manifest = {"source": "https://osf.io/jk9nb/", "session_mapping_url": SESSION_URL,
                "session_mapping_sha256": hashlib.sha256(raw).hexdigest(),
                "files": files}
    verify_pin(manifest, pin)
    (output/"session_numbering.xlsx").write_bytes(raw)
    (output/"manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    print("Completed external source staging; no raw data in checkout.", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    fetch(external_path(a.out))


if __name__ == "__main__":
    main()

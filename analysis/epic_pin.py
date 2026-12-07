"""Verify the frozen source manifest without publishing participant file paths."""
import hashlib
import json
from pathlib import Path

PIN = Path(__file__).with_name("epic-source-pin.json")
KEYS = ("path", "source_run", "url", "size", "sha256")


def fingerprint(manifest):
    canonical = {
        "session_mapping_sha256": manifest["session_mapping_sha256"],
        "files": sorted(tuple(r[k] for k in KEYS) for r in manifest["files"]),
    }
    encoded = json.dumps(canonical, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
    return hashlib.sha256(encoded.encode()).hexdigest()


def read_pin():
    return json.loads(PIN.read_text(encoding="utf-8"))


def verify_pin(manifest, pin=None):
    if pin is None:
        pin = read_pin()
    if (len(manifest["files"]) != pin["file_count"]
            or fingerprint(manifest) != pin["manifest_projection_sha256"]):
        raise ValueError("Manifest differs from frozen source fingerprint")

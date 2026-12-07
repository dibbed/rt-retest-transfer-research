import unittest

from analysis.epic_pin import fingerprint, verify_pin


class EpicPinTests(unittest.TestCase):
    def test_manifest_order_invariant_and_tamper_evident(self):
        row = dict(path="synthetic", source_run=2, url="https://example.org/a", size=5, sha256="x")
        row2 = dict(row, path="synthetic2")
        manifest = {"session_mapping_sha256": "test", "files": [row, row2]}
        pin = {"file_count": 2, "manifest_projection_sha256": fingerprint(manifest)}
        verify_pin(dict(manifest, files=[row2, row]), pin)
        with self.assertRaises(ValueError):
            verify_pin(dict(manifest, files=[dict(row, size=6), row2]), pin)

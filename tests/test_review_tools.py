import tempfile
import unittest
from pathlib import Path

from scripts import qa, reproduce

class ReviewToolsTests(unittest.TestCase):
    def test_outside_path_and_same_tree_rejection(self):
        with tempfile.TemporaryDirectory() as td:
            a = Path(td)
            with self.assertRaises(ValueError):
                reproduce.external_path(a / "nested", root=a)
            with self.assertRaises(ValueError):
                reproduce.check_separate(a, a / "nested")

    def test_json_compare_tolerance_does_not_ignore_layout(self):
        self.assertTrue(reproduce.near_equal({"x":[1, .1]}, {"x":[1, .10000000001]}))
        self.assertFalse(reproduce.near_equal({"x":[1, .1]}, {"x":[1, .11]}))
        self.assertFalse(reproduce.near_equal({"x":[1, .1]}, {"x":[.1, 1]}))

    def test_existing_input_path_not_modified(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "untouched"
            p.mkdir()
            (p / "sentinel").write_bytes(b"keep")
            with self.assertRaises(ValueError):
                reproduce.fetch_inputs(p)
            self.assertEqual((p / "sentinel").read_bytes(), b"keep")

    def test_bilingual_readme_numeric_parity(self):
        root = reproduce.ROOT
        names = ("Hedge 2018", "Hedge 2019", "Enkavi", "WashU")
        values = []
        for f in ("README.md", "README.fa.md"):
            a = root.joinpath(f).read_text(encoding="utf-8")
            values.append([line.split("|")[2:5] for line in a.splitlines() if line.startswith("| ") and
                           any(x in line for x in names)])
        self.assertEqual(len(values[0]), 5)
        self.assertEqual(values[0],values[1])

    def test_formatter_does_not_scan_indented_examples(self):
        md = "See [table](t.csv#codes).\n~~~python\n[tool](does-not-exist)\n~~~\n[link]: e.md\n"
        self.assertEqual(list(qa.links(md)), ["t.csv#codes", "e.md"])

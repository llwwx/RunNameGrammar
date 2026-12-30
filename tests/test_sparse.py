"""Regression cases for sparse."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import runnamegrammar as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="sparse"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class SparseTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("sparse.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "sparse.json"), "--json"]), 1)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def test_uneven_grid(self):
        result = check()
        self.assertEqual(result["summary"]["planned_runs"], 3)
        self.assertEqual(result["summary"]["missing_grid"], 2)
        self.assertEqual(
            result["details"]["unexpected"], [{"version": "v1", "seed": 1, "split": "test"}]
        )
        self.assertTrue(check(names=["v1__00__val", "v1__0__test", "v1__1__val"])["ok"])

    def test_no_completed_runs(self):
        result = check(names=[])
        self.assertEqual(result["summary"]["missing_grid"], 3)
        self.assertFalse(result["ok"])

    def test_duplicate_semantic_key(self):
        row = load()["expected_runs"][0]
        with self.assertRaisesRegex(ValueError, "duplicate planned"):
            check(expected_runs=[row, dict(row, seed="000")])

    def test_bad_sparse_cells(self):
        row = load()["expected_runs"][0]
        for bad in (
            [],
            [{}],
            [dict(row, extra=0)],
            [dict(row, seed=True)],
            [dict(row, seed=-1)],
            [dict(row, version=1)],
            [row] * 10001,
        ):
            with self.assertRaises(ValueError):
                check(expected_runs=bad)
        with self.assertRaisesRegex(ValueError, "choose"):
            check(expected={})

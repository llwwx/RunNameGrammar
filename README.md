<div align="center">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/RunNameGrammar/actions/workflows/ci.yml)

<img src="assets/banner.svg" alt="RunNameGrammar · Valid names, missing runs" width="100%">

**Parse experiment names into typed fields and compare them with a sparse run plan to find missing or unexpected jobs.**

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

## One-minute demo

Both seeds need validation, but only seed 0 needs a test run. A complete grid would invent a fourth job. The sparse plan flags `v1__1__test` as unexpected and finds two missing jobs.

From the checkout with Python 3.11 or later

```bash
python runnamegrammar.py examples/sparse.json --json
```

[Input](examples/sparse.json) → [Full report](examples/sparse.report.json) · `REVIEW` · exit `1`.

<img src="assets/concept.svg" alt="Both names parse. Only seed 0 has a planned test, leaving two jobs missing and seed 1’s test outside the plan." width="100%">

> Check the planned combinations, then queue seed 0 on test and seed 1 on val. The leading zero in 00 does not create another seed.

<details>
<summary>Inspect the JSON example</summary>

Reported `summary`

```json
{"names":2,"unique_runs":2,"violations":0,"missing_grid":2,"unexpected_grid":1,"planned_runs":3}
```

</details>

## Declare only scheduled combinations

Use `expected_runs` for 1 to 10,000 explicit objects. Each must supply exactly the fields in the grammar. Enum values are strings. Unsigned integers can be JSON integers or strings of one to nine ASCII digits. Seed `"00"` and seed `0` name the same run. Duplicate planned rows after normalization are invalid.

Start with `names: []` to inspect outstanding work before the first run. Read `details.missing` and `details.unexpected` as typed fields. Use `expected` for a full grid. The two plan forms are mutually exclusive. The checker neither creates runs nor renames files.

## Why RunNameGrammar?

- Leading zeros hide the same seed.
- A split name drifts.
- The experiment grid loses a cell.

## How it works

Parse names against an ordered list of fields. For example, `v1__01__val` and `v1__1__val` both have integer seed 1. After normalizing typed fields, check for aliases, missing runs and unexpected combinations.

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python runnamegrammar.py examples/clean.json
python -m pip install .
runnamegrammar examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
runnamegrammar examples/flagged.json
```

<img src="assets/demo.svg" alt="RunNameGrammar terminal runs, clean.json exits 0 and flagged.json exits 1" width="100%">

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from runnamegrammar import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["names"][1] = "v1__00__val"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "names": 2,
  "unique_runs": 1,
  "violations": 1,
  "missing_grid": 1,
  "unexpected_grid": 0
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
runnamegrammar examples/clean.json --json > report.json
```

## Input and output

delimiter nonempty string; fields list {name,type:enum/uint,values:list for enum}; names list strings. Optional expected map field to allowed typed values, complete grid max10000. No regex supplied by users.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `delimiter` | `__` | `__` |
| `fields` | array (3) | array (3) |
| `names` | array (2) | array (2) |
| `expected` | object (3) | object (3) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `names` | `2` | `2` |
| `unique_runs` | `2` | `1` |
| `violations` | `0` | `1` |
| `missing_grid` | `0` | `1` |
| `unexpected_grid` | `0` | `0` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
runnamegrammar [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

IDs are names only, not filesystem paths. A semantic collision does not prove identical run contents. No automatic renaming.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, standard library, v0.1.0, 0BSD" width="490">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)

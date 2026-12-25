<div align="center">

<img src="assets/banner.svg" alt="RunNameGrammar · Parse experiment IDs into explicit version, seed and split fields." width="100%">

**Parse experiment IDs into explicit version, seed and split fields.**

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/RunNameGrammar/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

## Why RunNameGrammar?

- Leading zeros hide the same seed.
- A split name drifts.
- The experiment grid loses a cell.

<img src="assets/concept.svg" alt="Compare clean and flagged examples · missing_grid" width="100%">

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

<img src="assets/demo.svg" alt="RunNameGrammar terminal output for both fixtures, exit codes 0 and 1" width="100%">

## How it works

Use a strict delimiter grammar and ordered field definitions with enum or unsigned-integer types. Parse names, canonicalize integer fields, detect semantic aliases (seed01 vs seed1) and validate a declared complete factorial expectation of field values.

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

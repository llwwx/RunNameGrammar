# RunNameGrammar

**Parse experiment IDs into explicit version, seed and split fields.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Use a strict delimiter grammar and ordered field definitions with enum or unsigned-integer types. Parse names, canonicalize integer fields, detect semantic aliases (seed01 vs seed1) and validate a declared complete factorial expectation of field values.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
runnamegrammar examples/clean.json
runnamegrammar examples/flagged.json --json
```

Or run without installing: `python runnamegrammar.py examples/clean.json`.

## Input contract

delimiter nonempty string; fields list {name,type:enum/uint,values:list for enum}; names list strings. Optional expected map field to allowed typed values, complete grid max10000. No regex supplied by users. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from runnamegrammar import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
names: 2
unique_runs: 2
violations: 0
missing_grid: 0
unexpected_grid: 0
exit: 0
```
### Flagged fixture

```text
names: 2
unique_runs: 1
violations: 1
missing_grid: 1
unexpected_grid: 0
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

IDs are names only, not filesystem paths. A semantic collision does not prove identical run contents. No automatic renaming.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.

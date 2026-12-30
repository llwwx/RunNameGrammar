"""Parse experiment IDs into explicit version, seed and split fields."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError(f"number out of range: {value}")
    return parsed


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "RunNameGrammar"
TAGLINE = "Parse experiment IDs into explicit version, seed and split fields."


def _sparse_plan(data, fields, token):
    """Validate each planned run as a complete row, without a Cartesian expansion."""
    plan = rows(data, "expected_runs")
    if not 1 <= len(plan) <= 10_000:
        raise ValueError("expected_runs requires 1 to 10000 rows")
    result = set()
    for index, row in enumerate(plan):
        if row.keys() != fields.keys():
            raise ValueError(f"expected_runs[{index}] must supply all fields")
        key = tuple(token(k, row[k]) for k in fields)
        if key in result:
            raise ValueError(f"duplicate planned run at row {index}")
        result.add(key)
    return result


def analyze(data, base_dir):
    import re
    from itertools import product

    sep = data["delimiter"]
    names = data["names"]
    fields = rows(data, "fields")
    if (
        not isinstance(sep, str)
        or not sep
        or not isinstance(names, list)
        or (not names and "expected_runs" not in data)
        or len(fields) == 0
        or len(fields) > 10
    ):
        raise ValueError("invalid grammar")
    fs = {}
    types = {}
    for f in fields:
        k = f["name"]
        t = f["type"]
        if not isinstance(k, str) or not k or k in fs or t not in ("enum", "uint"):
            raise ValueError("invalid field")
        vals = f.get("values", [])
        if t == "enum" and (
            not isinstance(vals, list)
            or not vals
            or any(not isinstance(v, str) or not v or sep in v for v in vals)
            or len(set(vals)) != len(vals)
        ):
            raise ValueError("invalid enum")
        fs[k] = set(vals) if t == "enum" else None
        types[k] = t
    parsed = {}
    errors = []
    out = []

    def token(k, v):
        if types[k] == "enum":
            if not isinstance(v, str) or v not in fs[k]:
                raise ValueError("enum")
            return v
        if type(v) is int:
            return integer(v, 0, 999_999_999)
        if not isinstance(v, str) or not re.fullmatch(r"[0-9]{1,9}", v):
            raise ValueError("uint")
        return int(v)

    for name in names:
        if not isinstance(name, str):
            raise ValueError("invalid name")
        chunks = name.split(sep)
        try:
            if len(chunks) != len(fs):
                raise ValueError("field_count")
            key = tuple(token(k, v) for k, v in zip(fs, chunks, strict=True))
        except ValueError as e:
            errors.append({"name": name, "reason": str(e)})
            continue
        if key in parsed:
            errors.append({"name": name, "reason": "semantic_collision", "first": parsed[key]})
        else:
            parsed[key] = name
        out.append({"name": name, "fields": dict(zip(fs, key, strict=True))})
    expected = data.get("expected")
    missing = []
    extra = []
    grid = None
    if "expected_runs" in data:
        if "expected" in data:
            raise ValueError("choose expected or expected_runs")
        grid = _sparse_plan(data, fs, token)
    elif expected is not None:
        if not isinstance(expected, dict) or expected.keys() != fs.keys():
            raise ValueError("invalid expected grid")
        vals = []
        for k in fs:
            rr = expected[k]
            if not isinstance(rr, list) or not rr:
                raise ValueError("invalid expected values")
            vs = [token(k, str(v)) for v in rr]
            if len(set(vs)) != len(vs):
                raise ValueError("duplicate expected values")
            vals.append(vs)
        if math.prod(map(len, vals)) > 10000:
            raise ValueError("grid too large")
        grid = set(product(*vals))
    if grid is not None:
        missing = [dict(zip(fs, x, strict=True)) for x in sorted(grid - parsed.keys())]
        extra = [dict(zip(fs, x, strict=True)) for x in sorted(parsed.keys() - grid)]
    result = report(
        not (errors or missing or extra),
        {
            "names": len(names),
            "unique_runs": len(parsed),
            "violations": len(errors),
            "missing_grid": len(missing),
            "unexpected_grid": len(extra),
        },
        {"parsed": out, "errors": errors, "missing": missing, "unexpected": extra},
    )
    if "expected_runs" in data:
        result["summary"]["planned_runs"] = len(grid)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
            parse_float=_finite_float,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

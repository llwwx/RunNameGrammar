<div align="center">

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/RunNameGrammar/actions/workflows/ci.yml)

<img src="assets/banner.zh-CN.svg" alt="RunNameGrammar · 名字都合法，实验却没跑齐" width="100%">

**把实验名称解析为有类型的字段，对照稀疏计划找出漏跑和计划外的实验。**

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

## 一分钟试跑

两颗种子都安排验证，但只安排种子 0 测试。完整网格会多出一个任务。稀疏计划能识别计划外的 `v1__1__test`，并找出两个缺项。

在仓库根目录用 Python 3.11 或更高版本运行

```bash
python runnamegrammar.py examples/sparse.json --json
```

[输入](examples/sparse.json) → [完整报告](examples/sparse.report.json)，`REVIEW`，退出码 `1`。

<img src="assets/concept.zh-CN.svg" alt="两个名称都能解析。只有种子 0 安排了测试，结果漏了两项，种子 1 的测试在计划之外。" width="100%">

> 核对计划组合，再补跑种子 0 的 test 和种子 1 的 val。00 的前导零不会产生新种子。

<details>
<summary>查看 JSON 示例</summary>

报告中的 `summary`

```json
{"names":2,"unique_runs":2,"violations":0,"missing_grid":2,"unexpected_grid":1,"planned_runs":3}
```

</details>

## 只声明计划内的组合

使用 `expected_runs` 显式声明 1 到 10,000 个对象。每项都要准确包含语法定义的所有字段。枚举值为字符串，无符号整数可写成 JSON 整数或包含 1 到 9 位 ASCII 数字的字符串。种子 `"00"` 和 `0` 表示同一任务。归一化后不得出现重复计划。

首次运行前可传 `names: []` 查看待办。按类型解析的缺失与计划外字段分别见 `details.missing` 和 `details.unexpected`。完整网格仍使用 `expected`，两种计划不可同时指定。检查不会创建任务或重命名文件。

## 为什么用 RunNameGrammar

- 前导零掩盖等价种子。
- 划分名称变化。
- 实验网格缺少组合。

## 工作原理

按声明顺序解析名称中的枚举和无符号整数字段。例如，`v1__01__val` 和 `v1__1__val` 中的整数种子都解析为 1。按类型归一字段后，检查语义别名、缺少的任务和计划外组合。

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python runnamegrammar.py examples/clean.json
python -m pip install .
runnamegrammar examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
runnamegrammar examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="RunNameGrammar 终端实录，clean.json 退出码 0，flagged.json 退出码 1" width="100%">

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "names": 2,
  "unique_runs": 1,
  "violations": 1,
  "missing_grid": 1,
  "unexpected_grid": 0
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
runnamegrammar examples/clean.json --json > report.json
```

## 输入与输出

`delimiter` 是非空分隔符。`fields` 按顺序声明 `name` 与 `type`，类型为 `enum` 或 `uint`。枚举字段另需 `values`。`names` 是字符串数组。可选的 `expected` 按字段列出完整网格的取值，组合总数最多为 10,000。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `delimiter` | `__` | `__` |
| `fields` | 数组 (3) | 数组 (3) |
| `names` | 数组 (2) | 数组 (2) |
| `expected` | 对象 (3) | 对象 (3) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `names` | `2` | `2` |
| `unique_runs` | `2` | `1` |
| `violations` | `0` | `1` |
| `missing_grid` | `0` | `1` |
| `unexpected_grid` | `0` | `0` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
runnamegrammar [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

标识按名称处理，不作为文件路径使用。名称归一后相同不能证明运行内容相同。工具不执行重命名。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，仅用标准库，版本 0.1.0，0BSD" width="490">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)

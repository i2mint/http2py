# About this build

This documentation was built on **2026-12-23 16:02 UTC** from commit 1524c78 on branch master, for **http2py 0.1.46** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 1524c785a5a512e0330066853a438f2128c5e2e8 |
| Branch              | master                                   |
| Tags at this commit | 0.1.46                                   |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/http2py        |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/http2py                                                                |
| Run          | 51375755149                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | 152fa4caa538f4a811443dc506059869b0af48b1 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.28  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                           |
|---------------|---------------------------|
| theme         | auto (Sphinx theme furo)  |
| accent        | #466400                   |
| api_generator | autosummary               |
| ignore        | tests/, scrap/, examples/ |
| agent_outputs | true                      |
| aggregates    | md                        |
| ai_artifacts  | true                      |

## Package on PyPI

Latest release: 0.1.46, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/i2mint/http2py && cd http2py
git checkout 1524c785a5a512e0330066853a438f2128c5e2e8
pip install "epythet==0.2.28"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).

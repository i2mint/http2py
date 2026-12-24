# About this build

This documentation was built on **2026-12-24 08:32 UTC** from commit 1ad33ea on branch master, for **http2py 0.1.47** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.1.47) is ahead of the latest release on PyPI (0.1.46): these docs describe unreleased code.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 1ad33eab73e7c43255d51d48670f0e1444857647 |
| Branch              | master                                   |
| Tags at this commit | 0.1.47                                   |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/http2py        |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/http2py                                                                |
| Run          | 51546077159                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | 4c59c0417596b39444b80b4b0191ce28dceab699 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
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

Latest release: 0.1.46, older than the documented version (0.1.47).

## Reproduce

```bash
git clone https://github.com/i2mint/http2py && cd http2py
git checkout 1ad33eab73e7c43255d51d48670f0e1444857647
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).

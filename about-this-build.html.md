# About this build

This documentation was built on **2026-12-24 08:43 UTC** from commit a10a683 on branch master, for **http2py 0.1.48** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.1.48) is ahead of the latest release on PyPI (0.1.47): these docs describe unreleased code.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | a10a68306b4761f97f017d87f4b36c1bc0126ed5 |
| Branch              | master                                   |
| Tags at this commit | 0.1.48                                   |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/http2py        |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/http2py                                                                |
| Run          | 51547852051                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | ffbf66845df601b2cd0af84876b60d9e39de2c10 (in the history of the built commit) |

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

Latest release: 0.1.47, older than the documented version (0.1.48).

## Reproduce

```bash
git clone https://github.com/i2mint/http2py && cd http2py
git checkout a10a68306b4761f97f017d87f4b36c1bc0126ed5
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).

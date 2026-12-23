# About this build

This documentation was built on **2026-12-23 14:52 UTC** from commit cbc76ba on branch master, for **http2py 0.1.45** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | cbc76bacaf4b303a9e862da3714bbe7f3440bc4f |
| Branch              | master                                   |
| Tags at this commit | 0.1.45                                   |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/http2py        |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/http2py                                                                |
| Run          | 51360744079                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | 90363bfa30a54125624b9024f58293a4d4c472d0 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.26  |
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

Latest release: 0.1.45, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/i2mint/http2py && cd http2py
git checkout cbc76bacaf4b303a9e862da3714bbe7f3440bc4f
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).

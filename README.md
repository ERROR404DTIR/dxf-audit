# dxf-audit

<p align="center"><img src="assets/banner.svg" alt="dxf-audit animated banner" width="100%"></p>

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Dependencies](https://img.shields.io/badge/dependencies-none-success)](#)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A read-only preflight for ASCII DXF drawings. It reports entity types, layer usage and approximate drawing bounds without requiring a CAD application.

## Features
- Counts entities in the ENTITIES section by DXF type.
- Summarizes layers and common geometry coordinates.
- Calculates approximate bounds for lines, circles, arcs and lightweight polylines.
- Flags malformed group-code/value pairs and missing sections.

## Run
Requires Python 3.9 or newer. No package installation is needed.

```bash
python3 main.py drawing.dxf
python3 main.py drawing.dxf --json
python3 main.py --self-test
```

## Scope
Only ASCII DXF is supported. Bounds are conservative: ARC is represented by its full circle, and complex block transforms are not expanded.

## Project layout
```text
dxf-audit/
├── main.py
├── assets/banner.svg
├── LICENSE
└── .github/workflows/test.yml
```

## Contributing
Run the self-test before opening a pull request. Keep unsupported syntax explicit and report malformed input with actionable errors.

More tools and notes: [error404dt.ir](https://error404dt.ir).

# PyGuard

PyGuard is a small command-line tool for reviewing Python project dependencies. It reads dependency declarations, checks pinned packages against PyPI, optionally looks up known vulnerabilities through OSV, and writes a machine-readable report.

## Features

- Read `requirements.txt` (including nested `-r` files) and `pyproject.toml`.
- Check exact pinned versions against the latest release listed on PyPI.
- Optionally query OSV for known advisories affecting pinned versions.
- Export JSON reports and a basic CycloneDX 1.5 SBOM.
- Run locally or from GitHub Actions.

## Install

```bash
python -m pip install .
```

Python 3.10 or newer is supported.

## Usage

```bash
pyguard scan . --json report.json
pyguard scan . --check-vulnerabilities --json report.json --sbom sbom.json
```

Use `pyguard scan --help` to see all options. Network checks require internet access. PyPI's latest version is not a compatibility recommendation: review release notes and test upgrades before changing your project.

## Scope and limitations

PyGuard does not install, upgrade, or modify dependencies. It currently focuses on declared dependencies and exact pins; ranges and environment-specific resolution are not a substitute for a lockfile. Private package indexes and complete dependency-graph resolution are not supported. OSV results depend on the data returned by the OSV service. This tool is an aid to review, not a complete security assessment.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
```

Contributions and bug reports are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## License

MIT. See [LICENSE](LICENSE).

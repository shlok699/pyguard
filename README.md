# PyGuard

<p align="center">
  <img src="assets/pyguard-banner.svg" alt="PyGuard — Scan, Analyze, Review" width="100%">
</p>

<p align="center">
  <a href="https://github.com/shlok699/pyguard/actions/workflows/ci.yml"><img src="https://github.com/shlok699/pyguard/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License"></a>
</p>

**PyGuard** is a lightweight command-line dependency auditing tool for Python projects. It reviews declared dependencies, compares exact version pins with releases published on PyPI, and can check pinned packages for known security advisories through the Open Source Vulnerabilities (OSV) service.

It is designed to give maintainers a clear, machine-readable view of dependency freshness and known vulnerability data without changing the project environment.

## What PyGuard does

- **Reads dependency declarations** from `requirements.txt`, nested requirement files, and `pyproject.toml`.
- **Reviews pinned versions** by comparing exact pins with the latest release listed on PyPI.
- **Checks known vulnerabilities** through OSV when vulnerability checking is enabled.
- **Produces audit artifacts** as JSON and a CycloneDX 1.5 software bill of materials (SBOM).
- **Fits into automation** and can be run locally or from GitHub Actions.

## Quick start

### Requirements

- Python 3.10 or newer
- Internet access for PyPI and OSV lookups

### Install from source

```bash
git clone https://github.com/shlok699/pyguard.git
cd pyguard
python -m pip install .
```

### Run an audit

Scan the current project and write a JSON report:

```bash
pyguard scan . --json report.json
```

Include OSV vulnerability checks and generate an SBOM:

```bash
pyguard scan . --check-vulnerabilities --json report.json --sbom sbom.json
```

See all available options:

```bash
pyguard scan --help
```

## How the audit works

1. PyGuard reads supported dependency declarations in the target project.
2. It identifies exact pinned package versions.
3. It queries PyPI to compare those pins with the latest published releases.
4. When requested, it queries OSV for known advisories affecting the pinned versions.
5. It writes the requested JSON report and/or CycloneDX SBOM.

<details>
<summary><strong>Example workflow</strong></summary>

```bash
pyguard scan . --check-vulnerabilities --json report.json --sbom sbom.json
```

Review the generated report before making dependency changes. A newer release is not automatically a safe or compatible upgrade.

</details>

## Output formats

| Format | Purpose |
| --- | --- |
| JSON | Machine-readable audit results for scripting and review |
| CycloneDX 1.5 | SBOM output describing the dependencies PyGuard identified |

## Scope and limitations

PyGuard is a dependency review aid, not a complete security scanner.

- It does not install, upgrade, or modify project dependencies.
- Its current checks focus on declared dependencies and exact version pins.
- Version ranges and environment-specific resolution are not a substitute for a lockfile.
- Private package indexes and complete dependency-graph resolution are not currently supported.
- Vulnerability results depend on the data returned by the OSV service.
- A PyPI latest-version comparison is informational; it does not establish compatibility or recommend an upgrade.

Use PyGuard alongside lockfiles, tests, code review, and other security controls.

## Development

Set up a development environment:

```bash
python -m pip install -e ".[dev]"
```

Run the test suite and lint checks:

```bash
python -m pytest
ruff check .
```

The GitHub Actions workflow runs these checks across the supported Python versions.

## Contributing

Bug reports, focused improvements, and documentation updates are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

For security-related reports, follow the process in [SECURITY.md](SECURITY.md).

## License

PyGuard is released under the [MIT License](LICENSE).

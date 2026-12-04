"""Command-line interface."""

import argparse
from pathlib import Path

from .audit import audit_dependencies
from .parsers import discover_dependencies
from .report import write_json, write_sbom


def main() -> int:
    parser = argparse.ArgumentParser(prog="pyguard", description="Review Python dependencies.")
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan", help="Scan declared project dependencies.")
    scan.add_argument("path", nargs="?", default=".", help="Project directory.")
    scan.add_argument("--requirements", help="Use this requirements file.")
    scan.add_argument("--check-vulnerabilities", action="store_true")
    scan.add_argument("--json", dest="json_path", type=Path)
    scan.add_argument("--sbom", type=Path)
    args = parser.parse_args()
    dependencies, notes = discover_dependencies(Path(args.path), args.requirements)
    for note in notes:
        print(f"note: {note}")
    findings = audit_dependencies(dependencies, args.check_vulnerabilities)
    for item in findings:
        dep = item.dependency
        version = dep.version or "not pinned"
        latest = item.latest_version or "unavailable"
        print(f"{dep.name} ({version}) -> latest: {latest}")
        if item.vulnerabilities:
            print(f"  advisories: {len(item.vulnerabilities)}")
        if item.error:
            print(f"  lookup error: {item.error}")
    if args.json_path:
        write_json(findings, args.json_path)
    if args.sbom:
        write_sbom(findings, args.sbom)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

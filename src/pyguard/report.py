"""JSON and CycloneDX report writers."""

import json
from pathlib import Path

from .models import AuditFinding


def write_json(findings: list[AuditFinding], path: Path) -> None:
    payload = {"tool": "PyGuard", "version": "0.1.0", "findings": [item.to_dict() for item in findings]}
    path.write_text(json.dumps(payload, indent=2) + "\\n", encoding="utf-8")


def write_sbom(findings: list[AuditFinding], path: Path) -> None:
    components = []
    for item in findings:
        dep = item.dependency
        component = {"type": "library", "name": dep.name, "purl": f"pkg:pypi/{dep.name}"}
        if dep.version:
            component["version"] = dep.version
        components.append(component)
    payload = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "components": components,
    }
    path.write_text(json.dumps(payload, indent=2) + "\\n", encoding="utf-8")

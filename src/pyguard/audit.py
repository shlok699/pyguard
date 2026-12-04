"""Dependency audit orchestration."""

import requests

from .clients import RegistryClient
from .models import AuditFinding, Dependency


def audit_dependencies(
    dependencies: list[Dependency],
    check_vulnerabilities: bool = False,
    client: RegistryClient | None = None,
) -> list[AuditFinding]:
    registry = client or RegistryClient()
    findings: list[AuditFinding] = []
    for dependency in dependencies:
        finding = AuditFinding(dependency=dependency)
        try:
            finding.latest_version = registry.latest_version(dependency.name)
            if check_vulnerabilities and dependency.version:
                finding.vulnerabilities = registry.vulnerabilities(
                    dependency.name, dependency.version
                )
        except (requests.RequestException, ValueError, KeyError) as exc:
            # Keep the scan running when a registry request or response is invalid.
            finding.error = f"{type(exc).__name__}: {exc}"
        findings.append(finding)
    return findings

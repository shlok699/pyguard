import json

from pyguard.models import AuditFinding, Dependency
from pyguard.report import write_json, write_sbom


def test_json_report(tmp_path):
    output = tmp_path / "report.json"
    write_json([AuditFinding(Dependency(name="requests", version="2.31.0"))], output)
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data["tool"] == "PyGuard"
    assert data["findings"][0]["dependency"]["name"] == "requests"
    assert output.read_text(encoding="utf-8").endswith("\n")


def test_cyclonedx_report(tmp_path):
    output = tmp_path / "sbom.json"
    write_sbom([AuditFinding(Dependency(name="requests", version="2.31.0"))], output)
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data["bomFormat"] == "CycloneDX"
    assert data["components"][0]["name"] == "requests"
    assert data["components"][0]["version"] == "2.31.0"
    assert output.read_text(encoding="utf-8").endswith("\n")

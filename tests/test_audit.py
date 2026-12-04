import requests

from pyguard.audit import audit_dependencies
from pyguard.models import Dependency


class FlakyRegistry:
    def latest_version(self, name):
        if name == "broken-package":
            raise requests.ConnectionError("temporary network failure")
        return "1.2.3"

    def vulnerabilities(self, name, version):
        return []


def test_registry_failure_does_not_stop_remaining_dependencies():
    dependencies = [
        Dependency(name="broken-package"),
        Dependency(name="healthy-package"),
    ]

    findings = audit_dependencies(dependencies, client=FlakyRegistry())

    assert findings[0].error.startswith("ConnectionError:")
    assert findings[1].error is None
    assert findings[1].latest_version == "1.2.3"

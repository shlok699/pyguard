"""Small HTTP clients for PyPI and OSV."""
import requests

PYPI_URL = "https://pypi.org/pypi/{name}/json"
OSV_URL = "https://api.osv.dev/v1/query"


class RegistryClient:
    def __init__(self, timeout: float = 10.0):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "PyGuard/0.1.0"})

    def latest_version(self, name: str) -> str:
        response = self.session.get(PYPI_URL.format(name=name), timeout=self.timeout)
        response.raise_for_status()
        return response.json()["info"]["version"]

    def vulnerabilities(self, name: str, version: str) -> list[dict]:
        response = self.session.post(
            OSV_URL,
            json={"package": {"name": name, "ecosystem": "PyPI"}, "version": version},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json().get("vulns", [])

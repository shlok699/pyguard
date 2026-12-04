"""Small data models used by the audit pipeline."""
from dataclasses import asdict, dataclass, field


@dataclass
class Dependency:
    name: str
    specifier: str = ""
    version: str | None = None
    source: str = ""
    notes: list[str] = field(default_factory=list)


@dataclass
class AuditFinding:
    dependency: Dependency
    latest_version: str | None = None
    vulnerabilities: list[dict] = field(default_factory=list)
    error: str | None = None

    def to_dict(self) -> dict:
        return {
            "dependency": asdict(self.dependency),
            "latest_version": self.latest_version,
            "vulnerabilities": self.vulnerabilities,
            "error": self.error,
        }

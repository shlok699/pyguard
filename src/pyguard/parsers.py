"""Conservative readers for common Python dependency declarations."""
from pathlib import Path
import re

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib

from packaging.requirements import InvalidRequirement, Requirement

from .models import Dependency

_HASH_RE = re.compile(r"\s+--hash=[^\s]+")
_COMMENT_RE = re.compile(r"\s+#.*$")


def _parse_requirement_line(line: str, source: str) -> Dependency | None:
    cleaned = _COMMENT_RE.sub("", line.strip())
    cleaned = _HASH_RE.sub("", cleaned).strip()
    if not cleaned or cleaned.startswith("#") or cleaned.startswith("-"):
        return None
    try:
        req = Requirement(cleaned)
    except InvalidRequirement:
        return None
    exact = [s.version for s in req.specifier if s.operator in ("==", "===") and "*" not in s.version]
    version = exact[0] if len(exact) == 1 else None
    return Dependency(
        name=req.name,
        specifier=str(req.specifier),
        version=version,
        source=source,
        notes=[f"environment marker: {req.marker}"] if req.marker else [],
    )


def _deduplicate(items: list[Dependency]) -> list[Dependency]:
    merged: dict[str, Dependency] = {}
    for item in items:
        key = item.name.lower().replace("_", "-")
        if key not in merged:
            merged[key] = item
            continue
        current = merged[key]
        if item.version and not current.version:
            current.version = item.version
        if item.specifier and item.specifier not in current.specifier:
            current.specifier = ", ".join(filter(None, [current.specifier, item.specifier]))
        current.notes.extend(note for note in item.notes if note not in current.notes)
    return sorted(merged.values(), key=lambda dep: dep.name.lower())


def parse_requirements(path: Path, _seen: set[Path] | None = None) -> tuple[list[Dependency], list[str]]:
    """Parse requirements files, following nested -r includes and avoiding cycles."""
    seen = _seen if _seen is not None else set()
    path = path.resolve()
    notes: list[str] = []
    if path in seen:
        return [], [f"Skipped recursive requirements include: {path}"]
    if not path.exists():
        return [], [f"Requirements file not found: {path}"]
    seen.add(path)
    dependencies: list[Dependency] = []
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if line.startswith(("-r ", "--requirement ")):
            nested, nested_notes = parse_requirements(path.parent / line.split(maxsplit=1)[1], seen)
            dependencies.extend(nested)
            notes.extend(nested_notes)
            continue
        dep = _parse_requirement_line(raw, f"{path.name}:{number}")
        if dep:
            dependencies.append(dep)
        elif line and not line.startswith(("#", "-", "--")):
            notes.append(f"Skipped unparsed line {path.name}:{number}")
    return _deduplicate(dependencies), notes


def parse_pyproject(path: Path) -> tuple[list[Dependency], list[str]]:
    if not path.exists():
        return [], [f"pyproject.toml not found: {path}"]
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    project = data.get("project", {})
    raw = list(project.get("dependencies", []))
    for group in project.get("optional-dependencies", {}).values():
        raw.extend(group)
    dependencies: list[Dependency] = []
    notes: list[str] = []
    for item in raw:
        dep = _parse_requirement_line(item, path.name)
        if dep:
            dependencies.append(dep)
        else:
            notes.append(f"Skipped unsupported dependency declaration: {item}")
    return _deduplicate(dependencies), notes


def discover_dependencies(project_dir: Path, requirements: str | None = None):
    project_dir = project_dir.resolve()
    if requirements:
        return parse_requirements(project_dir / requirements)
    dependencies: list[Dependency] = []
    notes: list[str] = []
    req_file, pyproject = project_dir / "requirements.txt", project_dir / "pyproject.toml"
    if req_file.exists():
        found, messages = parse_requirements(req_file)
        dependencies.extend(found)
        notes.extend(messages)
    if pyproject.exists():
        found, messages = parse_pyproject(pyproject)
        dependencies.extend(found)
        notes.extend(messages)
    return _deduplicate(dependencies), notes

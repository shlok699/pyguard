from pathlib import Path

from pyguard.parsers import parse_pyproject, parse_requirements


def test_requirements_and_nested_include(tmp_path: Path):
    (tmp_path / "base.txt").write_text("requests==2.31.0\n", encoding="utf-8")
    (tmp_path / "requirements.txt").write_text(
        "-r base.txt\npackaging>=23\n# comment\n", encoding="utf-8"
    )
    dependencies, notes = parse_requirements(tmp_path / "requirements.txt")
    assert [item.name for item in dependencies] == ["packaging", "requests"]
    assert next(item for item in dependencies if item.name == "requests").version == "2.31.0"
    assert notes == []


def test_pyproject_dependencies(tmp_path: Path):
    path = tmp_path / "pyproject.toml"
    path.write_text(
        '[project]\ndependencies = ["requests>=2.0", "packaging==24.0"]\n'
        '[project.optional-dependencies]\ndev = ["pytest>=8"]\n',
        encoding="utf-8",
    )
    dependencies, notes = parse_pyproject(path)
    assert {item.name for item in dependencies} == {"requests", "packaging", "pytest"}
    assert notes == []

 
def test_requirements_comments_and_hashes_are_removed(tmp_path: Path):
    path = tmp_path / "requirements.txt"
    path.write_text(
        "requests==2.31.0 --hash=sha256:abcdef  # pinned dependency\n",
        encoding="utf-8",
    )
    dependencies, notes = parse_requirements(path)
    assert len(dependencies) == 1
    assert dependencies[0].name == "requests"
    assert dependencies[0].version == "2.31.0"
    assert notes == []

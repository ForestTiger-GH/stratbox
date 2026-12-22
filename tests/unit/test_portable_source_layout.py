"""Portable package layout, import isolation and source export checks."""
from pathlib import Path
import sys
import tomllib
from zipfile import ZipFile

import pytest

from scripts.inspect_reference_wheel import inspect_archive
from stratbox.sdk import source_layout as layout


def package(directory, *, host=False):
    directory.mkdir(parents=True)
    (directory / "__init__.py").write_text("raise AssertionError('candidate was executed')")
    if host:
        (directory / "_stratbox_runtime.py").write_text("raise AssertionError('host was executed')")
    return directory


@pytest.fixture
def checkout(tmp_path):
    project = tmp_path / "stratbox"
    package(project / "src/stratbox")
    (project / "pyproject.toml").write_text('[project]\nname = "stratbox"')
    return project


def test_discovery_uses_package_only(checkout):
    source = package(checkout.parent / "stratbox-example/src/stratbox_example", host=True)
    extra = package(checkout / "src/stratbox_other")
    package(checkout.parent / "unrelated/src/stratbox_external", host=True)
    package(checkout.parent / "stratbox-foreign/src/stratbox_mismatch", host=True)
    before = list(sys.path)
    found = layout._packages(checkout)
    assert found == {"stratbox_example": source, "stratbox_other": extra}
    finder = layout._WorkspaceImports(found)
    assert finder.find_spec("stratbox") is None
    assert finder.find_spec("json") is None
    assert finder.find_spec("stratbox_external") is None
    assert finder.find_spec("stratbox_other").origin == str(extra / "__init__.py")
    digest = layout._digest(source)
    (source.parent.parent / "pyproject.toml").write_text("unused")
    repo = source.parent.parent
    (repo / ".git").mkdir()
    for relative in ("tests/test_sample.py", "docs/guide.md", "README.md"):
        path = repo / relative
        path.parent.mkdir(exist_ok=True)
        path.write_text("extra")
    package(repo / "tests/src/stratbox_example", host=True)
    assert layout._packages(checkout) == found
    assert layout._digest(source) == digest
    (repo / ".git").rmdir()
    new = checkout / "src" / source.name
    source.rename(new)
    assert layout._packages(checkout)["stratbox_example"] == new
    assert layout._digest(new) == digest
    (new / "data.csv").write_text("new")
    assert layout._digest(new) != digest
    assert sys.path == before


def test_duplicate_is_rejected_before_import(checkout):
    package(checkout / "src/stratbox_example", host=True)
    package(checkout.parent / "stratbox-example/src/stratbox_example", host=True)
    with pytest.raises(RuntimeError, match="две копии"):
        layout._packages(checkout)


def test_missing_or_multiple_hosts_do_not_import_any_package(checkout, monkeypatch):
    monkeypatch.setattr(layout.stratbox, "__file__", str(checkout / "src/stratbox/__init__.py"))
    before = list(sys.meta_path)
    package(checkout / "src/stratbox_other")
    with pytest.raises(RuntimeError, match="не найдено"):
        layout.activate_sources(require_host=True)
    package(checkout / "src/stratbox_a", host=True)
    package(checkout / "src/stratbox_b", host=True)
    with pytest.raises(RuntimeError, match="несколько"):
        layout.activate_sources(require_host=True)
    assert sys.meta_path == before


def test_rejects_redirected_package(checkout):
    other = package(checkout.parent / "elsewhere")
    try:
        (checkout / "src/stratbox_other").symlink_to(other, target_is_directory=True)
    except OSError:
        pytest.skip("This host cannot create test links")
    with pytest.raises(RuntimeError, match="ссылки"):
        layout._packages(checkout)


def test_core_package_never_includes_other_roots(checkout):
    root = Path(__file__).resolve().parents[2]
    with (root / "pyproject.toml").open("rb") as stream:
        rules = tomllib.load(stream)["tool"]["setuptools"]["packages"]["find"]
    assert rules["include"] == ["stratbox", "stratbox.*"] and rules["namespaces"] is False
    archive = checkout / "sample.whl"
    with ZipFile(archive, "w") as bundle:
        bundle.write(checkout / "src/stratbox/__init__.py", "stratbox/__init__.py")
        bundle.writestr("stratbox_other/__init__.py", "unrelated")
    with pytest.raises(ValueError, match="unexpected_source_root"):
        inspect_archive(archive, source=checkout / "src/stratbox")

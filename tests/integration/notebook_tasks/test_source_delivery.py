"""An extracted source release can carry only the clean clients."""
import json
from zipfile import ZipFile

import pytest

from scripts.build_analytical_notebooks import build
from scripts.package_analytical_release import package_sources
from scripts.release_qualification import validate_template


@pytest.mark.parametrize("trial", [False, True])
def test_identical_source_delivery(tmp_path, trial):
    revision = "a" * 40
    root = tmp_path / "clients"
    first = build(root, revision=revision, trial=trial)
    second = build(tmp_path / "again", revision=revision, trial=trial)
    assert [p.read_bytes() for p in first] == [p.read_bytes() for p in second]
    target = tmp_path / "clients.zip"
    with pytest.raises(ValueError, match="approved generator"):
        package_sources(root, revision, tmp_path / "other.zip", trial=not trial)
    with pytest.raises(TypeError):
        package_sources(root, revision, tmp_path / "bad.zip", trial="False")
    package_sources(root, revision, target, trial=trial)
    with ZipFile(target) as bundle:
        assert len(bundle.namelist()) == 8
        for p in first:
            raw = bundle.read("notebooks/" + p.name)
            assert raw == p.read_bytes()
            intro = "".join(json.loads(raw)["cells"][0]["source"])
            assert "© 2026 ForestTiger-GH. All rights reserved." in intro
            assert "`LICENSE`" in intro
    item = first[0]
    doc = json.loads(item.read_bytes())
    doc["cells"][0]["source"].append("local note")
    item.write_text(json.dumps(doc))
    with pytest.raises(ValueError):
        package_sources(root, revision, tmp_path / "invalid.zip", trial=trial)


@pytest.mark.parametrize("field", ["attachment", "output", "url", "metadata", "credential"])
def test_hidden_material_is_denied(tmp_path, field):
    doc = json.loads(build(tmp_path, revision="a" * 40)[0].read_bytes())
    validate_template(doc)
    if field == "attachment":
        doc["cells"][0]["attachments"] = {"x": {"text/plain": "example"}}
    if field == "output":
        doc["cells"][2]["outputs"] = [{"output_type": "stream"}]
    if field == "url":
        doc["cells"][0]["source"].append("https://example.invalid/restricted")
    if field == "metadata":
        doc["metadata"]["extra"] = "value"
    if field == "credential":
        doc["cells"][2]["source"].append('TOKEN = "fixture"')
    with pytest.raises(ValueError):
        validate_template(doc)

"""Only test-local settings, no external process or source lookup."""
import os

import pytest

from stratbox.sdk import launch_settings as settings
from stratbox.sdk.launch_settings import LaunchError, read_settings, resolve_settings

pytestmark = pytest.mark.skipif(not hasattr(os, "getuid"), reason="personal POSIX profile")


def write(path, content=b"KEY=value\n", mode=0o600):
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(content)
    path.chmod(mode)
    return path


def test_precedence_and_no_merging(tmp_path):
    a = write(tmp_path / "stratbox.env")
    b = write(tmp_path / "keys/filestore.env", b"OTHER=unused")
    with pytest.raises(LaunchError, match="CONFIG_AMBIGUOUS"):
        resolve_settings({}, tmp_path)
    primary = write(tmp_path / "keys/stratbox.env", b"OTHER=1\nOTHER=2\n")
    assert resolve_settings({}, tmp_path)[0] == primary
    assert read_settings(resolve_settings({}, tmp_path), {"KEY"}) == {}
    assert resolve_settings({"STRATBOX_SETTINGS_FILE": str(b)}, tmp_path)[0] == b
    with pytest.raises(LaunchError, match="CONFIG_NOT_FOUND"):
        resolve_settings({"STRATBOX_SETTINGS_FILE": str(tmp_path / "absent")}, tmp_path)
    with pytest.raises(LaunchError, match="CONFIG_INVALID_PATH"):
        resolve_settings({"STRATBOX_SETTINGS_FILE": a.name}, tmp_path)
    with pytest.raises(LaunchError, match="CONFIG_AMBIGUOUS"):
        resolve_settings({"STRATBOX_SETTINGS_FILE": str(b)}, tmp_path, path=str(a))


@pytest.mark.parametrize("data,code", [
    (b"\xff", "CONFIG_ENCODING"), (b"a=\x00", "CONFIG_ENCODING"),
    (b"x" * 65537, "CONFIG_TOO_LARGE"), (b"secret-marker\n", "CONFIG_INVALID_LINE"),
    (b"KEY='secret-marker", "CONFIG_INVALID_LINE"),
    (b"KEY=secret-marker\nSTRATBOX_KEY=again", "CONFIG_DUPLICATE_KEY"),
])
def test_bad_file_is_safe(tmp_path, data, code):
    file = write(tmp_path / "keys/stratbox.env", data)
    with pytest.raises(LaunchError, match=code) as err:
        read_settings(resolve_settings({}, tmp_path), {"KEY"})
    assert str(file) not in str(err.value) and "secret-marker" not in repr(err.value)


@pytest.mark.parametrize("mode", [0o600, 0o640, 0o644])
def test_personal_and_managed_acl(tmp_path, mode):
    file = write(tmp_path / "keys/stratbox.env", b"\xef\xbb\xbfSTRATBOX_KEY=\"a=b\"\r\n", mode)
    ref = resolve_settings({}, tmp_path)
    if mode == 0o600:
        assert read_settings(ref, {"KEY"}) == {"KEY": "a=b"}
    else:
        with pytest.raises(LaunchError, match="CONFIG_FILE_PERMISSIONS") as err:
            read_settings(ref, {"KEY"})
        assert f"{mode:04o}" in str(err.value)
    with pytest.raises(LaunchError, match="CONFIG_POLICY_REQUIRED"):
        read_settings(ref, {"KEY"}, managed=True)
    file.parent.chmod(0o770)
    with pytest.raises(LaunchError, match="CONFIG_CHANGED"):
        read_settings(ref, {"KEY"})
    with pytest.raises(LaunchError, match="CONFIG_DIRECTORY_PERMISSIONS.*1.*0770"):
        read_settings(resolve_settings({}, tmp_path), {"KEY"})


def test_pin_rejects_edits_replacement_and_links(tmp_path, monkeypatch):
    file = write(tmp_path / "keys/stratbox.env")
    ref = resolve_settings({}, tmp_path)
    monkeypatch.setattr(settings, "_binding", None)
    settings.bind_settings(ref)
    assert settings.selected_settings() == ref
    write(tmp_path / "new").replace(file)
    with pytest.raises(LaunchError, match="CONFIG_CHANGED"):
        read_settings(ref, {"KEY"})
    with pytest.raises(LaunchError, match="CONFIG_CHANGED"):
        settings.bind_settings(resolve_settings({}, tmp_path))
    second = tmp_path / "copy"
    os.link(file, second)
    with pytest.raises(LaunchError, match="CONFIG_CHANGED"):
        read_settings(resolve_settings({}, tmp_path), {"KEY"})
    file.unlink()
    file.symlink_to(second)
    with pytest.raises(LaunchError, match="CONFIG_INVALID_PATH"):
        resolve_settings({}, tmp_path)


def test_owner_failure_never_shows_a_path(tmp_path, monkeypatch):
    file = write(tmp_path / "keys/stratbox.env")
    ref = resolve_settings({}, tmp_path)
    monkeypatch.setattr(os, "getuid", lambda: file.stat().st_uid + 1)
    with pytest.raises(LaunchError, match="CONFIG_OWNER") as err:
        read_settings(ref, {"KEY"})
    assert str(tmp_path) not in str(err.value)

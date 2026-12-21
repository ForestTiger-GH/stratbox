"""Admission checks compare selected dependencies with the live kernel."""
from importlib.metadata import version
import sys
from types import SimpleNamespace

import packaging
from packaging.requirements import Requirement
import pytest

from stratbox.core.runtime import dependencies


def test_loaded_dependency_cannot_be_substituted_by_new_metadata(monkeypatch):
    assert Requirement('packaging>=23').specifier.contains(version('packaging'))
    monkeypatch.setattr(packaging, '__version__', '1.0')
    with pytest.raises(dependencies.MissingExtra) as error:
        dependencies.require_extra('packaging', 'notebooks', requirement=Requirement('packaging>=23'))
    assert error.value.reason == 'version_incompatible'
    assert error.value.detail == 'loaded_version_mismatch'


@pytest.mark.parametrize('warm', [False, True])
def test_shadowed_module_is_rejected_before_use(monkeypatch, tmp_path, warm):
    shadow = tmp_path / 'packaging.py'
    shadow.write_text('raise AssertionError("Unexpected import")', encoding='utf-8')
    if warm:
        monkeypatch.setattr(packaging, '__file__', str(shadow))
    else:
        monkeypatch.delitem(sys.modules, 'packaging')
        monkeypatch.setattr(dependencies, 'find_spec', lambda name: SimpleNamespace(origin=str(shadow)))
    with pytest.raises(dependencies.MissingExtra) as error:
        dependencies.require_extra('packaging', 'notebooks', distribution_name='packaging')
    assert error.value.detail == ('loaded_origin_mismatch' if warm else 'shadowed_module')
    assert str(tmp_path) not in str(error.value)


def test_native_import_failure_preserves_the_public_error_category(monkeypatch):
    def fail(name):
        raise OSError('internal loader detail')

    monkeypatch.setattr(dependencies, 'import_module', fail)
    with pytest.raises(dependencies.MissingExtra) as error:
        dependencies.require_extra('numpy', 'dataframe')
    assert error.value.reason == 'import_failed'
    assert error.value.detail == 'native_import_failed'
    assert 'internal loader detail' not in str(error.value)

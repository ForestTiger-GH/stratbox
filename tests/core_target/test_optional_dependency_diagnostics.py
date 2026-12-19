"""Optional format dependencies retain their code through utilities and SDK runs."""
import json
from types import SimpleNamespace

import pytest

from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.formats import docx, images, pptx
from stratbox.core.runtime import dependencies
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors import StratboxError, diagnostic_view, standard_error_catalog


def unavailable(module):
    raise ImportError('Private environment path and credentials must not be published')


def check_dependency(error, module, extra):
    assert isinstance(error, StratboxError)
    assert isinstance(error, ImportError)
    assert isinstance(error, dependencies.MissingExtra)
    assert error.code == 'provider.optional_dependency_missing'
    assert error.module == module and error.extra == extra
    assert dict(standard_error_catalog().get(error.code).validate_context(error.context)) == {
        'module': module, 'extra': extra, 'reason': 'import_failed'}
    occurrences = normalize_exception(error)
    assert occurrences[-1].code == error.code
    assert dict(occurrences[-1].context) == {'module': module, 'extra': extra, 'reason': 'import_failed'}
    assert occurrences[-1].omitted_context_fields == 0
    assert occurrences[-1].cause_refs
    assert 'Private' not in json.dumps([diagnostic_view(item) for item in occurrences])


def test_missing_extra_retains_importerror_and_exact_requested_dependency(monkeypatch):
    monkeypatch.setattr(dependencies, 'import_module', unavailable)
    with pytest.raises(ImportError) as failure:
        dependencies.require_extra('fixture.optional_backend', 'documents')
    check_dependency(failure.value, 'fixture.optional_backend', 'documents')


def test_available_extra_returns_the_actual_module_without_rewriting_import_errors(monkeypatch):
    module = SimpleNamespace(__name__='fixture.optional_backend')
    monkeypatch.setattr(dependencies, 'import_module', lambda name: module)
    assert dependencies.require_extra(module.__name__, 'documents') is module


@pytest.mark.parametrize('operation,arguments,module', (
    (docx.read_text, ('fixture.docx',), 'docx'),
    (docx.write_text, ('fixture.docx', 'A paragraph'), 'docx'),
    (pptx.read_text, ('fixture.pptx',), 'pptx'),
    (pptx.write_text, ('fixture.pptx', ('A title',)), 'pptx'),
    (images.read_pil, ('fixture.png',), 'PIL.Image'),
    (images.write_pil, ('fixture.png', None), 'PIL.Image'),
))
def test_document_and_image_helpers_report_dependency_before_storage(monkeypatch, operation, arguments, module):
    monkeypatch.setattr(dependencies, 'import_module', unavailable)
    for owner in (docx, pptx, images):
        monkeypatch.setattr(owner, 'read_bytes', lambda *args, **kwargs: pytest.fail('Unexpected storage read'))
        monkeypatch.setattr(owner, 'write_bytes', lambda *args, **kwargs: pytest.fail('Unexpected storage write'))
    with pytest.raises(ImportError) as failure:
        operation(*arguments)
    check_dependency(failure.value, module, 'documents')


@pytest.mark.parametrize('signature,module,extra', (
    (b'PK\x03\x04', 'docx', 'documents'),
    (b'%PDF-1.4\n', 'pypdf', 'pdf'),
))
def test_selected_document_backend_failure_is_typed_before_format_parsing(monkeypatch, signature, module, extra):
    original = dependencies.import_module

    def selected_import(name):
        return unavailable(name) if name == module else original(name)

    monkeypatch.setattr(dependencies, 'import_module', selected_import)
    with StrategyBox() as box:
        with box.invoke('command.document.decode', inputs={'material': Material(signature)}) as result:
            assert result.outcome == 'failed' and not result.outputs
            failures = [item for item in result.diagnostics if item.code == 'provider.optional_dependency_missing']
            assert len(failures) == 1
            assert dict(failures[0].context) == {'module': module, 'extra': extra, 'reason': 'import_failed'}
            assert failures[0].omitted_context_fields == 0
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes


def test_missing_extra_discloses_only_a_bounded_logical_reference():
    private = 'https://private.example/backend?token=private'
    error = dependencies.MissingExtra(private, 'documents')
    occurrence = normalize_exception(error)[-1]
    assert occurrence.code == 'provider.optional_dependency_missing'
    assert occurrence.context['module'].startswith('sha256:')
    assert occurrence.omitted_context_fields == 0
    assert 'private' not in json.dumps(diagnostic_view(occurrence))


@pytest.mark.parametrize('error,reason', [
    (ModuleNotFoundError(name='fixture'), 'missing_module'),
    (ModuleNotFoundError(name='nested'), 'missing_dependency'),
    (ImportError('private'), 'import_failed'),
    (OSError('private'), 'import_failed'),
])
def test_dependency_failure_is_distinguishable_without_import_details(monkeypatch, error, reason):
    def broken(name):
        raise error
    monkeypatch.setattr(dependencies, 'import_module', broken)
    with pytest.raises(dependencies.MissingExtra) as caught:
        dependencies.require_extra('fixture.optional_backend', 'documents')
    assert caught.value.reason == reason
    record = diagnostic_view(normalize_exception(caught.value)[-1])
    assert record['context']['reason'] == reason and 'private' not in json.dumps(record)


def test_installed_incompatible_module_is_not_treated_as_absent():
    from packaging.requirements import Requirement
    with pytest.raises(dependencies.MissingExtra) as caught:
        dependencies.require_extra('packaging', 'notebooks', requirement=Requirement('packaging<1'))
    assert caught.value.reason == 'version_incompatible'

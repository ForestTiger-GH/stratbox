"""Reference guards retain their established condition as admitted diagnostics."""
from copy import deepcopy
from dataclasses import replace
from datetime import date
from importlib import resources
from io import StringIO
import csv
import json
from types import SimpleNamespace

import pandas as pd
import pytest

from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.shared.errors import StratboxError, standard_error_catalog
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.reference import assets
from stratbox.shared.reference.assets import ReferenceError, load_reference, parse_reference_manifest, qualified_reference_use
from stratbox.shared.reference.banks import names as bank_names, registry as banks
from stratbox.shared.reference.geography import names as region_names, registry as geography
from stratbox.shared.reference.geography.models import RegionNameContext, RegionNameRule
from stratbox.shared.reference.geography.resolver import RegionNameResolver
from stratbox.shared.reference.okved2 import registry as okved


PACKAGE = 'stratbox.shared.reference.banks'


def checked(error, code, **context):
    assert isinstance(error, StratboxError)
    assert error.ref.code == error.code == code
    definition = standard_error_catalog().get(code)
    admitted = definition.validate_context(error.context)
    occurrence = normalize_exception(error)[-1]
    assert occurrence.code == code and occurrence.omitted_context_fields == 0
    assert dict(occurrence.context) == dict(admitted)
    for name, value in context.items():
        assert occurrence.context[name] == value
    return occurrence


def manifest():
    return json.loads(resources.files(PACKAGE).joinpath('_resources', 'manifest.json').read_bytes())


@pytest.mark.parametrize('change,condition', (
    ({'reference_id': 'reference.foreign'}, 'identity_mismatch'),
    ({'editions': [{}]}, 'independent_release'),
    ({'assets': []}, 'assets_required'),
    ({'assets': None}, 'assets_required'),
    ({'publisher': ''}, 'metadata_text'),
    ({'curator': 5}, 'metadata_text'),
    ({'source_url': False}, 'metadata_text'),
    ({'published_at': 20261129}, 'metadata_date'),
    ({'published_at': 'not-a-date'}, 'metadata_date'),
    ({'effective_from': '2026-11-29', 'effective_to': '2026-11-01'}, 'validity_interval'),
))
def test_manifest_document_conditions_have_explicit_finite_context(change, condition):
    document = manifest()
    document.update(change)
    with pytest.raises(ReferenceError) as failure:
        parse_reference_manifest(PACKAGE, document)
    checked(failure.value, 'reference.manifest_invalid', condition=condition)


@pytest.mark.parametrize('change,condition', (
    ({'path': 7}, 'asset_path'), ({'path': ''}, 'asset_path'),
    ({'path': '/absolute.csv'}, 'asset_path'), ({'path': 'a\\b.csv'}, 'asset_path'),
    ({'path': '../outside.csv'}, 'asset_path_escape'), ({'path': './inside.csv'}, 'asset_path_escape'),
    ({'role': 7}, 'asset_role_path'), ({'role': 'INVALID'}, 'asset_role_path'),
    ({'size': True}, 'asset_metadata'), ({'size': -1}, 'asset_metadata'),
    ({'required': 'true'}, 'asset_metadata'), ({'media_type': 'invalid'}, 'media_type'),
    ({'origin_kind': 'unreviewed'}, 'origin_kind'), ({'origin_kind': False}, 'metadata_text'),
    ({'sha256': 'invalid'}, 'malformed'),
))
def test_manifest_asset_conditions_have_explicit_finite_context(change, condition):
    document = manifest()
    document['assets'][0].update(change)
    with pytest.raises(ReferenceError) as failure:
        parse_reference_manifest(PACKAGE, document)
    checked(failure.value, 'reference.manifest_invalid', condition=condition)


@pytest.mark.parametrize('mode,condition', (
    ('duplicate_role', 'asset_role_path'), ('duplicate_path', 'asset_role_path'),
    ('missing_role', 'roles_incomplete'), ('missing_assets', 'malformed'),
    ('invalid_asset', 'malformed'), ('invalid_json', 'malformed'), ('invalid_document', 'identity_mismatch'),
))
def test_manifest_cross_asset_and_encoding_conditions_are_not_untyped(mode, condition):
    document = manifest()
    if mode == 'duplicate_role':
        document['assets'].append(deepcopy(document['assets'][0]))
    elif mode == 'duplicate_path':
        document['assets'][1]['path'] = document['assets'][0]['path']
    elif mode == 'missing_role':
        document['assets'] = document['assets'][:1]
    elif mode == 'missing_assets':
        del document['assets']
    elif mode == 'invalid_asset':
        document['assets'] = [None]
    elif mode == 'invalid_json':
        document = b'{'
    else:
        document = []
    with pytest.raises(ReferenceError) as failure:
        parse_reference_manifest(PACKAGE, document)
    checked(failure.value, 'reference.manifest_invalid', condition=condition)


@pytest.mark.parametrize('operation', ('load', 'parse'))
def test_unowned_reference_package_is_rejected_without_disclosing_its_locator(operation):
    secret = 'https://user:private@example.invalid/package?token=private'
    with pytest.raises(ReferenceError) as failure:
        load_reference(secret) if operation == 'load' else parse_reference_manifest(secret, {})
    occurrence = checked(failure.value, 'reference.manifest_invalid', condition='package_unowned')
    assert occurrence.context['package'].startswith('sha256:')
    assert 'private' not in json.dumps(dict(occurrence.context))


class MissingFile:
    def joinpath(self, *parts):
        return self

    def read_bytes(self):
        raise FileNotFoundError('private local path')


def test_missing_manifest_and_asset_retain_their_distinct_reference_boundary(monkeypatch):
    bundle = load_reference(PACKAGE)
    monkeypatch.setattr(assets.resources, 'files', lambda package: MissingFile())
    with pytest.raises(ReferenceError) as failure:
        load_reference(PACKAGE)
    checked(failure.value, 'reference.manifest_missing', package=PACKAGE)
    with pytest.raises(ReferenceError) as failure:
        bundle.read('aliases')
    checked(failure.value, 'reference.asset_missing', reference_id='reference.banks', role='aliases')


def test_reference_integrity_exposes_exact_expected_and_actual_bytes():
    bundle = load_reference(PACKAGE)
    original = bundle.asset('aliases')
    damaged = replace(original, identity=ByteIdentity('0' * 64, original.identity.size + 1))
    selected = replace(bundle, reference=replace(bundle.reference, assets=(damaged,)))
    with pytest.raises(ReferenceError) as failure:
        selected.read('aliases')
    checked(failure.value, 'reference.asset_integrity_mismatch',
        expected_sha256='0' * 64, actual_sha256=original.identity.sha256,
        expected_size=original.identity.size + 1, actual_size=original.identity.size)


def test_undeclared_role_never_stringifies_an_arbitrary_object():
    class UnsafeRole:
        def __str__(self):
            raise AssertionError('Arbitrary object traversal')
    with pytest.raises(ReferenceError) as failure:
        load_reference(PACKAGE).asset(UnsafeRole())
    checked(failure.value, 'reference.role_undeclared', role=None)


@pytest.mark.parametrize('count', (0, 2))
def test_reference_receipt_cardinality_reports_the_actual_count(count):
    receipts = []
    load_reference(PACKAGE).read('aliases', inputs=receipts)
    with pytest.raises(ReferenceError) as failure:
        qualified_reference_use(receipts * count, package=PACKAGE, role='aliases')
    checked(failure.value, 'reference.receipt_cardinality', expected_count=1, actual_count=count)


@pytest.mark.parametrize('field,value', (
    ('role', 'other'), ('identity', ByteIdentity.of(b'other')),
    ('content_basis', ByteIdentity.of(b'other basis')), ('media_type', 'text/plain'),
    ('availability', 'reference_only'),
))
def test_unqualified_receipt_names_the_mismatched_evidence_field(field, value):
    receipts = []
    load_reference(PACKAGE).read('aliases', inputs=receipts)
    receipts[0] = replace(receipts[0], **{field: value})
    with pytest.raises(ReferenceError) as failure:
        qualified_reference_use(receipts, package=PACKAGE, role='aliases')
    checked(failure.value, 'reference.receipt_unqualified', mismatched_fields=(field,))


@pytest.mark.parametrize('raw,condition,row', (
    (b'wrong\nvalue\n', 'aliases_columns', None),
    (b'canon,alias\n,ALIAS\n', 'alias_empty', 2),
    (b'canon,alias\nFIRST,ALIAS\nSECOND,ALIAS\n', 'alias_conflict', 3),
    (b'canon,alias\nB,A\nC,B\n', 'alias_chain', None),
))
def test_bank_alias_conditions_preserve_the_actual_rule_and_row(raw, condition, row):
    bundle = SimpleNamespace(read=lambda *args, **kwargs: raw)
    with pytest.raises(ReferenceError) as failure:
        banks._aliases(bundle)
    checked(failure.value, 'reference.banks_invalid', condition=condition,
            **({'row': row} if row is not None else {}))


@pytest.mark.parametrize('method,frame,condition', (
    ('selection', pd.DataFrame({'bank': ['A']}), 'selection_columns'),
    ('selection', pd.DataFrame({'bank': ['A'], 'enabled': ['unknown']}), 'selection_enabled'),
    ('legacy', pd.DataFrame({'regn': ['1']}), 'legacy_columns'),
    ('legacy', pd.DataFrame({'regn': ['1'], 'sort': ['unknown']}), 'legacy_sort'),
    ('legacy', pd.DataFrame({'regn': ['1'], 'sort': ['Infinity']}), 'legacy_sort'),
))
def test_bank_selection_and_legacy_guards_remain_specific(monkeypatch, method, frame, condition):
    monkeypatch.setattr(banks, '_csv', lambda *args, **kwargs: frame)
    with pytest.raises(ReferenceError) as failure:
        banks._enabled_selection(None, {}, []) if method == 'selection' else banks._legacy_sort(None, [])
    checked(failure.value, 'reference.banks_invalid', condition=condition)


def test_official_bank_and_okved_missing_columns_report_exact_requirements(monkeypatch):
    monkeypatch.setattr(pd, 'read_excel', lambda *args, **kwargs: pd.DataFrame({'wrong': [1]}))
    with pytest.raises(ReferenceError) as failure:
        banks.read_official_registry()
    checked(failure.value, 'reference.banks_invalid', condition='official_columns', missing_columns=('bnk_name', 'cregnum'))
    monkeypatch.setattr(okved, '_read_csv', lambda *args, **kwargs: pd.DataFrame({'Code': ['A']}))
    with pytest.raises(ReferenceError) as failure:
        okved.read()
    checked(failure.value, 'reference.okved_schema_invalid', missing_columns=('name', 'razdel'))


RULE = RegionNameRule('fixture.alpha', 'Alpha', 'Alpha', 'fixture', '01', 'subject', review_basis='reviewed')


@pytest.mark.parametrize('rules,condition', (
    ((object(),), 'rule_type'), ((replace(RULE, review_basis=None),), 'rule_identity'),
    ((RULE, RULE), 'rule_duplicate'), ((replace(RULE, kind='invalid'),), 'kind_or_alias'),
    ((replace(RULE, source_family=' '),), 'context_restriction'),
    ((replace(RULE, effective_from='2026-11-01'),), 'validity_date'),
    ((replace(RULE, effective_from=date(2026, 11, 29), effective_to=date(2026, 11, 1)),), 'validity_interval'),
    ((), 'empty_ruleset'),
))
def test_supplied_geography_rules_retain_the_violated_contract(rules, condition):
    with pytest.raises(ReferenceError) as failure:
        geography.validate_region_rules(rules)
    checked(failure.value, 'reference.geography_invalid', condition=condition)


def geography_csv(**changes):
    row = {'rule_id': RULE.rule_id, 'alias': RULE.alias, 'canonical_name': RULE.canonical_name,
        'subject_namespace': RULE.subject_namespace, 'subject_id': RULE.subject_id, 'kind': RULE.kind,
        'perimeter_id': '', 'source_family': '', 'effective_from': '', 'effective_to': '', 'review_basis': RULE.review_basis}
    row.update(changes)
    stream = StringIO()
    writer = csv.DictWriter(stream, fieldnames=sorted(row))
    writer.writeheader()
    writer.writerow(row)
    return stream.getvalue().encode()


@pytest.mark.parametrize('raw,condition', (
    (b'wrong\nvalue\n', 'aliases_columns'),
    (geography_csv(alias=''), 'alias_row'),
    (geography_csv(effective_from='invalid'), 'validity_date'),
    (geography_csv(effective_from='2026-11-29', effective_to='2026-11-01'), 'validity_interval'),
    (geography_csv(kind='unknown'), 'alias_kind'),
))
def test_packaged_geography_rows_report_schema_date_or_kind_before_resolution(monkeypatch, raw, condition):
    bundle = SimpleNamespace(read=lambda *args: raw, snapshot_identity=ByteIdentity.of(raw))
    monkeypatch.setattr(geography, 'load_reference', lambda package: bundle)
    with pytest.raises(ReferenceError) as failure:
        geography.read_rules()
    checked(failure.value, 'reference.geography_invalid', condition=condition)


@pytest.mark.parametrize('options,condition', (
    ({'as_of': '2026-11-29'}, 'context_date'), ({'observed_kind': 'unknown'}, 'context_kind'),
    ({'observed_kind': []}, 'context_kind'),
    ({'source_family': ''}, 'context_field'), ({'source_code': '01'}, 'context_namespace'),
))
def test_geography_matching_context_guards_are_typed(options, condition):
    with pytest.raises(ValueError) as failure:
        RegionNameContext(**options)
    checked(failure.value, 'reference.geography_invalid', condition=condition)


@pytest.mark.parametrize('field', ('placement', 'case_mode', 'drop_bank'))
@pytest.mark.parametrize('value', ('unknown', []))
def test_bank_lexical_option_guard_identifies_the_field(field, value):
    with pytest.raises(ValueError) as failure:
        bank_names.normalize_bank_spelling('Alpha', **{field: value})
    checked(failure.value, 'reference.banks_invalid', condition='name_option', field=field)


@pytest.mark.parametrize('operation,code', (
    (lambda: bank_names.resolve_bank_name(1, aliases={}), 'reference.banks_invalid'),
    (lambda: region_names.normalize_region_label(1), 'reference.geography_invalid'),
    (lambda: RegionNameResolver(rules=(RULE,)).resolve(1), 'reference.geography_invalid'),
))
def test_reference_name_type_guards_keep_typeerror_semantics(operation, code):
    with pytest.raises(TypeError) as failure:
        operation()
    checked(failure.value, code, condition='name_type')


def test_registration_input_guard_is_typed_without_opening_the_reference(monkeypatch):
    monkeypatch.setattr(banks, 'load_reference', lambda *args: pytest.fail('Reference access before input admission'))
    with pytest.raises(ReferenceError) as failure:
        banks.resolve_bank_entity('')
    checked(failure.value, 'reference.banks_invalid', condition='registration_identifier')

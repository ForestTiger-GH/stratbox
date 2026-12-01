"""Logical source assets, physical editions and representation namespaces."""
from dataclasses import replace

import pytest

from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.processing.basis import source_asset_basis, source_asset_representation
from stratbox.shared.data.qualifications import ScopeRef
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.identity import ByteIdentity


def use(data=b'first', **coordinate):
    return SourceUse(SourceCoordinate(source_id='source', issue_id='2026-01-01', asset_id='main',
        material_identity=ByteIdentity.of(data), **coordinate), 'publication_acquisition', 'verified')


def test_bytes_change_within_one_logical_asset_preserves_exact_source_witness():
    first, revised = use(), use(b'revised')
    a = source_asset_basis(first, representation='Application/JSON; charset=utf-8')
    b = source_asset_basis(revised, representation='application/json')
    assert a.subject_key == b.subject_key and a.exact_identity != b.exact_identity
    assert a.exact_identity == fingerprint(first.coordinate.material_identity)
    assert source_asset_representation(a) == 'application/json'
    assert a.relevant_scope == ScopeRef('source', 'source')
    assert restore_tree(canonical_tree(a)) == a
    # Interpretation changes cannot rename the underlying observed byte asset.
    semantic = replace(first, coordinate=replace(first.coordinate, layout_identity='new-layout', semantic_identity='new-rule'))
    assert source_asset_basis(semantic, representation='application/json') == a


def test_issue_asset_and_known_representation_are_independent_coordinates():
    first = use()
    original = source_asset_basis(first, representation='application/json')
    other_issue = replace(first, coordinate=replace(first.coordinate, issue_id='2026-02-01'))
    other_asset = replace(first, coordinate=replace(first.coordinate, asset_id='notes'))
    assert source_asset_basis(other_issue, representation='application/json').subject_key != original.subject_key
    assert source_asset_basis(other_asset, representation='application/json').subject_key != original.subject_key
    assert source_asset_basis(first, representation='application/xml').subject_key != original.subject_key


def test_generic_namespace_remains_distinct_from_qualified_representation():
    first = use()
    generic = source_asset_basis(first, representation='application/octet-stream')
    for unknown in ('unknown', '*/*', 'binary/octet-stream', ''):
        assert source_asset_basis(first, representation=unknown) == generic
    assert generic.subject_key != source_asset_basis(first, representation='application/json').subject_key


def test_partial_coordinate_wrong_scope_and_invalid_media_are_refused():
    first = use()
    with pytest.raises(ValueError, match='asset_basis_unqualified'):
        source_asset_basis(replace(first, coordinate=replace(first.coordinate, asset_id=None)), representation='application/json')
    with pytest.raises(ValueError, match='asset_scope_mismatch'):
        source_asset_basis(first, representation='application/json', scope=ScopeRef('source', 'other'))
    with pytest.raises(ValueError, match='asset_representation_unqualified'):
        source_asset_basis(first, representation='caller arbitrary format')

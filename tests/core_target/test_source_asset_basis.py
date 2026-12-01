"""Observed asset basis needs exact material and competent source attribution."""
from dataclasses import replace

from stratbox.core.execution.acceptance.qualifications import _source_asset_uses
from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.qualifications import RuleDefinition, RuleRef, ScopeRef
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.processing.basis import source_asset_representation
from stratbox.shared.identity import ByteIdentity


def fixture():
    body = Material(b'<fixture/>', 'application/xml')
    coordinate = SourceCoordinate(source_id='fixture.asset', issue_id='2026-01',
        asset_id='main', material_identity=body.identity)
    use = SourceUse(coordinate, qualification='identified')
    value = IdentifiedMaterial(body, SourceClaim('fixture.asset', '2026-01', 'main'))
    rule = RuleDefinition(RuleRef('fixture.attribution', 'exact-rule'), 'source_attribution',
        ScopeRef('source', 'fixture.asset'), ('fixture:identify',), ('value.canonical',))
    return value, use, rule


def test_source_asset_basis_is_bound_to_exact_trusted_attribution_scope():
    value, use, rule = fixture()
    (basis,) = _source_asset_uses(value, {'trusted_source_uses': (use,)}, (rule,))
    assert basis.kind == 'source_asset'
    assert basis.subject_key.kind == 'source_asset'
    assert basis.relevant_scope == rule.scope
    assert source_asset_representation(basis) == 'application/xml'


def test_source_labels_or_an_unrelated_qualification_cannot_mint_asset_basis():
    value, use, rule = fixture()
    assert _source_asset_uses(value, {'source_uses': (use,)}, (rule,)) == ()
    assert _source_asset_uses(value, {'trusted_source_uses': (use,)}, ()) == ()
    assert _source_asset_uses(value, {'trusted_source_uses': (use,)},
        (replace(rule, kind='valid_observations'),)) == ()
    assert _source_asset_uses(value, {'trusted_source_uses': (use,)},
        (replace(rule, scope=ScopeRef('source', 'other.source')),)) == ()


def test_other_bytes_or_incomplete_coordinates_cannot_bind_this_asset():
    value, use, rule = fixture()
    for coordinate in (replace(use.coordinate, material_identity=ByteIdentity.of(b'other')),
            replace(use.coordinate, asset_id=None)):
        assert _source_asset_uses(value, {'trusted_source_uses': (replace(use, coordinate=coordinate),)},
            (rule,)) == ()


def test_generic_publisher_mime_proves_observed_bytes_without_scientific_format():
    value, use, rule = fixture()
    for media_type in ('application/octet-stream', None, 'not-a-media-type'):
        generic = replace(value, material=replace(value.material, media_type=media_type))
        (basis,) = _source_asset_uses(generic, {'trusted_source_uses': (use,)}, (rule,))
        assert source_asset_representation(basis) == 'application/octet-stream'
        assert basis.relevant_scope == rule.scope

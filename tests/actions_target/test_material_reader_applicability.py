"""Material reader failures follow actual policy and accepted carrier types."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog.diagnostics import RETAINED_READER, STAGED_READER, system_error_codes
from stratbox.actions.commands.json.decode import DEFINITION
from stratbox.actions.model import LogicalOutputPolicy, PortContract
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material, StagedMaterialRef


@pytest.mark.parametrize('carrier,retained,staged', (
    (Material, False, False), (bytes, False, False),
    (ImmutableMaterialRef, True, False), (StagedMaterialRef, False, True),
    (IdentifiedMaterial, True, True), (object, True, True),
))
def test_material_binding_reader_profiles_follow_the_selected_input(carrier, retained, staged):
    definition = replace(DEFINITION, id='command.fixture.renamed_decoder',
        inputs={'material': PortContract('material', carrier)})
    codes = system_error_codes(definition)
    assert bool(RETAINED_READER & codes) is retained
    assert bool(STAGED_READER & codes) is staged
    if retained:
        assert RETAINED_READER <= codes
    if staged:
        assert STAGED_READER <= codes
    unrelated = system_error_codes(replace(definition, logical_output=LogicalOutputPolicy()))
    assert not (RETAINED_READER | STAGED_READER) & unrelated


def test_certificate_acceptance_failure_follows_validation_authority():
    code = 'validation.certificate_authority_or_binding_required'
    assert code not in system_error_codes(DEFINITION)
    validation = replace(DEFINITION,
        logical_output=LogicalOutputPolicy(authority='validation'))
    assert code in system_error_codes(validation)

"""Archive depth is enforced equally for explicit and discovered formats."""
import pytest

from stratbox.actions.catalog import standard_action_catalog
from stratbox.actions.preparation.recipes import resolve_recipe
from stratbox.actions.plan import TemplateInput


def resolved(identifier, parameters):
    catalog = standard_action_catalog()
    return resolve_recipe(catalog.get(identifier), {'material': TemplateInput('material')}, parameters, None, catalog)


@pytest.mark.parametrize('identifier', ['operation.series.extract_any', 'operation.series.extract_archive'])
def test_explicit_archive_cannot_bypass_zero_depth_limit(identifier):
    with pytest.raises(ValueError, match='recipe.archive_depth_limit'):
        resolved(identifier, {'format': 'zip', 'max_archive_depth': 0})


def test_dispatched_nonarchive_routes_receive_only_their_parameters():
    definition = resolved('operation.series.extract_any', {'max_archive_depth': 1})
    dispatch = definition.body.steps[-1]
    assert dispatch.alternative_parameters['xlsx'] == {'format': 'xlsx'}
    assert dispatch.alternative_parameters['zip'] == {'format': 'zip', 'archive_depth': 1}
    stopped = resolved('operation.series.extract_any', {'archive_depth': 1, 'max_archive_depth': 1})
    assert not {'zip', 'rar'} & stopped.body.steps[-1].alternatives.keys()


def test_nested_archive_member_selection_is_bounded_by_the_same_depth():
    nested = resolved('operation.series.extract_archive', {'archive_depth': 1, 'max_archive_depth': 2})
    assert {'zip', 'rar'} <= set(nested.body.steps[1].parameters['formats'])
    assert nested.body.steps[2].parameters['archive_depth'] == 1
    terminal = resolved('operation.series.extract_archive', {'archive_depth': 2, 'max_archive_depth': 2})
    assert not {'zip', 'rar'} & set(terminal.body.steps[1].parameters['formats'])


def test_generic_archive_members_do_not_inherit_the_container_format():
    from stratbox.actions.catalog import DomainCatalog
    from stratbox.actions.model.domains import CommandSpec, DomainSpec, PublicationSpec, SeriesSpec, ObservationSemantics
    from stratbox.actions.model import MethodRef
    from stratbox.actions.preparation import prepare
    from stratbox.shared.data.materials.carriers import Material
    method = MethodRef('stratbox.core.commands.serialization:value_encode')
    series = SeriesSpec('fixture.zip', PublicationSpec('fixture.zip', formats=frozenset({'zip'})),
        ObservationSemantics(), {'command.table.extract': CommandSpec(method),
            'command.table.interpret': CommandSpec(method)})
    domains = DomainCatalog({'fixture': DomainSpec('fixture', {}, {series.id: series})})
    plan = prepare('operation.series.extract_archive', inputs={'material': Material(b'archive', source_id=series.id)},
        target=series.id, domains=domains, build_identity='test')
    member = next(task for task in plan.tasks if task.kind == 'map').template
    dispatch = next(task for task in member.tasks if task.kind == 'dispatch')
    assert 'xlsx' in dispatch.alternatives and 'csv' in dispatch.alternatives
    assert not {'zip', 'rar'} & dispatch.alternatives.keys()
    from stratbox.actions.catalog import catalog_snapshot
    from stratbox.actions.preparation.verification import validate_catalog_binding
    validate_catalog_binding(plan, catalog_snapshot(domains=domains))


def test_opaque_legal_material_dispatch_cannot_borrow_a_physical_entrance():
    from stratbox.actions.catalog import catalog_snapshot
    from stratbox.actions.preparation import prepare
    from stratbox.actions.preparation.verification import validate_catalog_binding
    from stratbox.shared.data.materials.carriers import Material

    snapshot = catalog_snapshot()
    material = Material(b'pending inspection', 'application/octet-stream', 'fns.1yur')
    plan = prepare('operation.series.extract_any', target='fns.1yur',
                   snapshot=snapshot, inputs={'material': material}, outputs=('assessment',))
    dispatch = next(task for task in plan.tasks if task.kind == 'dispatch')
    assert set(dispatch.alternatives) == {'xls', 'xlsx', 'rar', 'zip'}
    assert set(plan.outputs) == {'assessment'}
    assert set(plan.scopes[-1].outputs) == {'dataset', 'assessment'}
    validate_catalog_binding(plan, snapshot)

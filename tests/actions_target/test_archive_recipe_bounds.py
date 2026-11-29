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

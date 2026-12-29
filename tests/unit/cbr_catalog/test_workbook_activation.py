"""Every activated workbook has a matching physical and statistical service."""
from stratbox.domains.russia.cbr.common.workbooks import BOOKS
from stratbox.domains.russia.cbr.domain import DOMAIN


def test_workbook_services_and_survey_have_disjoint_activation():
    assert len(BOOKS) == 40
    specialized = set()
    for key, book in BOOKS.items():
        series = DOMAIN.series[key]
        assert series.statistical_service == 'stratbox.domains.russia.cbr.common.service'
        assert series.record_profile_ids
        assert tuple(spec.sheets[0] for spec in series.extractions) == book.roles
        for command in ('command.records.validate', 'command.observations.standardise'):
            binding = series.commands[command]
            assert binding.settings.series_id == key
            assert binding.applicability.source_ids == {key}
            assert callable(binding.method.resolve())
        decode = series.commands.get('command.workbook.decode')
        if book.layout in ('F', 'X'):
            assert decode is None
            continue
        specialized.add(key)
        assert decode.settings.series_id == key
        assert callable(decode.method.resolve())
        assert tuple(book.variant_role(decode.settings, variant)
                     for variant in decode.settings.variants) == book.roles
    assert len(specialized) == 36
    survey = DOMAIN.series['cbr.project_finance.escrow']
    assert survey.id not in BOOKS
    binding = survey.commands['command.coverage.observe']
    assert binding.applicability.source_ids == {survey.id}
    assert set(binding.settings.values()) == {'publications', 'geography', 'workbook_indicators'}
    assert callable(binding.method.resolve())


def test_public_directory_lists_held_scopes_and_only_executable_formulas():
    from stratbox.domains.russia.cbr.common.service import plan_table
    from stratbox.sdk import Goal
    from stratbox.sdk.analytical import cbr_workbooks as books

    items = {item['code']: item for item in books.catalog()}
    assert len(items) == 40
    assert {k for k, item in items.items() if not item['rolling']} == {'C07', 'C08', 'C17', 'C18'}
    for code in ('F09', 'C20'):
        assert items[code]['alignment'] == 'conditional' and items[code]['restriction']
    assert 'overdue_share.rub' in items['C01']['calculated']
    assert 'apk.debt.total' in items['C07']['calculated']
    assert 'lpk.issued.source_fx' in items['C08']['calculated']
    for item in items.values():
        for key in item['calculated']:
            plan = plan_table(Goal('calculation', target=item['series'], result='records', table=key))
            assert plan['profile'] in item['profiles']
            assert set(plan['fields'] + plan['controls']) <= set(item['tables'])


def test_all_workbooks_inherit_standard_alignment_selectors_at_binding():
    import pytest
    from stratbox.actions.catalog import catalog_snapshot
    from stratbox.actions.model.parameter_profiles import parameter_contracts
    from stratbox.actions.preparation.binding import bind_command
    from stratbox.domains.russia.cbr.domain import _SERIES

    snapshot = catalog_snapshot()
    supplied = {'properties': ('quantity',), 'languages': ('en',), 'use': 'regional'}
    expected = parameter_contracts(tuple(supplied))
    originals = {series.id: series for series in _SERIES}
    for key in BOOKS:
        record = DOMAIN.series[key]
        align = 'command.observations.align'
        assert record.commands[align] == originals[key].commands[align]
        for action in (align, 'command.observations.standardise'):
            definition = snapshot.actions.get(action)
            schema = snapshot.parameters_for(action, key)
            assert all(schema[name] == contract for name, contract in expected.items())
            bound = bind_command(definition, record, key, supplied, {}, rule_definitions=snapshot.rules)
            assert all(bound.parameters[name] == value for name, value in supplied.items())
            with pytest.raises(TypeError, match='parameter.type_mismatch'):
                bind_command(definition, record, key, {'languages': 'en'}, {}, rule_definitions=snapshot.rules)

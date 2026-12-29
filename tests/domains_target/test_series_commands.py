"""Preserve subject-specific settings and parameter surfaces in shared command builders."""
from stratbox.domains.russia.cbr.domain import DOMAIN as CBR
from stratbox.domains.russia.frank_rg.domain import DOMAIN as FRANK
from stratbox.domains.russia.minfin.domain import DOMAIN as MINFIN


def test_cbr_statistical_bindings_are_series_local():
    matched = []
    for series in CBR.series.values():
        command = series.commands.get('command.table.interpret')
        if not command or command.method.locator != 'stratbox.domains.russia.cbr.methods.interpretation.statistics:interpret':
            continue
        if not hasattr(command.settings, 'corporate'):
            continue
        specification = series.commands['command.material.identify']
        requirement = specification.settings
        publication = series.publication
        assert requirement.series_id == series.id
        assert requirement.formats == publication.formats
        assert requirement.locator == publication.locator
        assert requirement.issue_required == (publication.issue_model == 'dated')
        assert command.applicability.source_ids == {series.id}
        if series.id == 'cbr.corporate_lending.corp_debt_subj':
            assert {'corporate_period', 'corporate_model_period'} <= set(command.parameters)
        if series.id == 'cbr.funding.funds_org':
            assert 'corporate_model_period' not in command.parameters
        matched.append(series.id)
    assert len(matched) >= 44


def test_delivered_reports_and_budget_tables_restrict_the_selected_source():
    for domain in (FRANK, MINFIN):
        for series in domain.series.values():
            command = series.commands['command.table.interpret']
            assert command.applicability.source_ids == {series.id}
            assert command.direct_errors

"""Every activated workbook has a matching physical and statistical service."""
from stratbox.domains.cbr.common.workbooks import BOOKS
from stratbox.domains.cbr.domain import DOMAIN


def test_workbook_services_and_survey_have_disjoint_activation():
    assert len(BOOKS) == 40
    specialized = set()
    for key, book in BOOKS.items():
        series = DOMAIN.series[key]
        assert series.statistical_service == 'stratbox.domains.cbr.common.service'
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

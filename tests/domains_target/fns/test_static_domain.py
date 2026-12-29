"""Static FNS declarations and scientific methods through standard value contracts."""
from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from stratbox.core.commands.decoding import json_decode, workbook_decode
from stratbox.domains.russia.fns.domain import DOMAIN
from stratbox.domains.russia.fns.common.publications import LEGAL_PUBLICATION, SME_PUBLICATION
from stratbox.domains.russia.fns.common.semantics import LEGAL_RULES, SME_RULES
from stratbox.domains.russia.fns.methods.tables.legal_entities import _selected_member as _legal_entities__selected_member
from stratbox.domains.russia.fns.methods.alignment.legal_entities import align as _legal_entities_align
from stratbox.domains.russia.fns.methods.interpretation.legal_entities import interpret as _legal_entities_interpret
from stratbox.domains.russia.fns.methods.tables.legal_entities import select_tables as _legal_entities_select_tables
from stratbox.domains.russia.fns.methods.publications.requests import prepare_request as _publications_prepare_request
from stratbox.domains.russia.fns.methods.alignment.sme import align_observations as _sme_align_observations
from stratbox.domains.russia.fns.methods.interpretation.sme import interpret_counters as _sme_interpret_counters
from stratbox.domains.russia.fns.methods.tables.sme import select_records as _sme_select_records
from stratbox.shared.data.publications import AssetSelection, PublicationAsset
from stratbox.shared.data.physical import JsonEvidence
from stratbox.shared.data.materials.carriers import Material
from .fixtures import FORM_EPOCHS, encoded, fixture, form_workbook


def context(**parameters):
    return SimpleNamespace(parameters=parameters, checkpoint=lambda: None)


def sme_value(day=date(2026, 11, 10), *, payload=None):
    material = Material(payload or encoded(fixture(day)), "application/json", "fns.sme")
    ctx = context(as_of=day.isoformat())
    physical = json_decode({"material": material}, None, ctx)["physical"]
    tables = _sme_select_records({"physical": physical}, SME_RULES, ctx)["tables"]
    return _sme_interpret_counters({"tables": tables}, SME_RULES, ctx)["dataset"]


def test_catalog_is_exact_immutable_and_every_method_resolves():
    from stratbox.actions.catalog import DomainCatalog, load_domains

    selected = load_domains(('fns',))
    assert selected.domains['fns'] is DOMAIN
    detached = DomainCatalog(selected.domains, selected.neutral_products)
    assert detached == selected
    assert detached.domains['fns'] is not DOMAIN
    with pytest.raises(TypeError):
        selected.domains['fns'] = None
    assert set(DOMAIN.series) == {"fns.sme", "fns.1yur"}
    with pytest.raises(TypeError):
        DOMAIN.series["invented"] = None
    for series in DOMAIN.series.values():
        for identifier, specification in series.commands.items():
            assert identifier.startswith("command.")
            assert callable(specification.method.resolve())
    assert {profile.id for profile in DOMAIN.record_profiles} == {'R1', 'R2', 'R3', 'R4', 'R5', 'RD'}
    assert DOMAIN.series['fns.1yur'].record_profile_ids == ('R1', 'R2')
    assert DOMAIN.series['fns.sme'].record_profile_ids == ('R3', 'R4', 'R5', 'RD')
    required = {'command.request.prepare', 'command.publication.scan', 'command.issue.select',
                'command.source.assess', 'command.table.extract', 'command.table.interpret',
                'command.observations.validate', 'command.records.validate',
                'command.observations.standardise'}
    for series in DOMAIN.series.values():
        assert required <= set(series.commands)
        for command in ('command.table.extract', 'command.table.interpret'):
            assert {'fields', 'statistical_selection'} <= set(series.commands[command].parameters)
    assert {'command.workbook.decode', 'command.archive.select'} <= set(DOMAIN.series['fns.1yur'].commands)


def test_readonly_post_and_asset_locator_preserve_the_published_date():
    asset = PublicationAsset("fns.sme", "2026-11-10", "statistics", SME_PUBLICATION.data_url, "json")
    request = _publications_prepare_request({"locator": asset}, SME_PUBLICATION, context(role="asset"))["request"]
    assert request.method == "POST" and request.read_only
    assert dict(request.form) == {"statDate": "10.11.2026"}
    assert request.metadata["issue_id"] == "2026-11-10"
    index = _publications_prepare_request({}, SME_PUBLICATION, context(role="index"))["request"]
    assert index.method == "GET" and index.url == SME_PUBLICATION.index_url


def test_legal_asset_request_is_dated_get_and_rejects_wrong_source():
    asset = PublicationAsset("fns.1yur", "2026-11-01", "main", "https://www.nalog.gov.ru/files/docs/gosreg/release.xlsx", "xlsx")
    request = _publications_prepare_request({"locator": asset}, LEGAL_PUBLICATION, context(role="asset"))["request"]
    assert request.method == "GET" and request.form is None
    with pytest.raises(ValueError, match="source_mismatch"):
        _publications_prepare_request({"locator": replace(asset, source_id="fns.sme")}, LEGAL_PUBLICATION, context())


def test_sme_all_present_counters_levels_and_unknown_fields_have_exact_coverage():
    values = fixture(count=3)
    values[0]["unknown"] = {"nested": True}
    dataset = sme_value(payload=encoded(values))
    assert {row["subject_namespace"] for row in dataset.rows} == {"fns.ssrf", "fns.sme.country"}
    assert len([row for row in dataset.rows if row["geographic_level"] == 0]) == 3 * 9
    assert any("unmapped_field:unknown" in item for item in dataset.assessment.findings)
    assert dataset.assessment.status == "partial"
    aligned = _sme_align_observations({"dataset": dataset}, SME_RULES, context())["dataset"]
    assert {row["metric"] for row in aligned.rows} >= {"cnt_total", "cnt_ul_total", "cnt_ip_total"}
    assert set(aligned.additions["indicator"]) == {"fns.sme.registered"}


def test_json_types_and_numeric_lexemes_are_physical_evidence_not_coerced_values():
    ctx = context()
    physical = json_decode({"material": Material(b'[{"n":1.2300e+2,"s":"101"}]')}, None, ctx)["physical"]
    assert physical.value[0]["n"] == Decimal("123.00")
    assert physical.tokens[(0, "n")] == "1.2300e+2"
    assert physical.value[0]["s"] == "101"


@pytest.mark.parametrize("damage", [
    lambda values: values[0].update(stat_date="09.11.2026 00:00:00"),
    lambda values: values[-1].update(cnt_total=True),
    lambda values: values[-1].update(cnt_total=999),
    lambda values: values.append(dict(values[-1])),
])
def test_sme_rejects_date_boolean_total_and_duplicate_contradictions(damage):
    values = fixture(count=3)
    damage(values)
    with pytest.raises(ValueError):
        sme_value(payload=encoded(values))


@pytest.mark.parametrize("day,source_epoch,indicators,kinds", FORM_EPOCHS)
def test_historical_legal_fields_use_cells_and_preserve_source_perimeter(day, source_epoch, indicators, kinds):
    ctx = context(as_of=day.isoformat())
    physical = workbook_decode({"material": Material(form_workbook(indicators, kinds, legacy=source_epoch == "A"))}, None, ctx)["physical"]
    tables = _legal_entities_select_tables({"physical": physical}, LEGAL_RULES, ctx)["tables"]
    dataset = _legal_entities_interpret({"tables": tables}, LEGAL_RULES, ctx)["dataset"]
    aligned = _legal_entities_align({"dataset": dataset}, LEGAL_RULES, ctx)["dataset"]
    assert len(dataset.rows) > 100
    assert {row["perimeter"] for row in dataset.rows} == {"published_national", "published_district", "published_territory"}
    assert "fns.1yur.not_ceased" in aligned.additions["indicator"]
    ceased = [i for i, row in enumerate(aligned.rows) if row["member"].startswith("Y3")]
    assert ceased and not any(aligned.additions["comparable"][i] for i in ceased)
    assert all("#member=" in row["evidence_ref"] and "cell=" in row["evidence_ref"] for row in dataset.rows)
    if source_epoch == "B":
        assert not any(row["metric"].endswith("_1023") for row in aligned.rows)


def test_json_physical_source_conflict_does_not_change_requested_series():
    physical = JsonEvidence(Material(b"[]", source_id="fns.1yur"), ({},))
    with pytest.raises(ValueError, match="source_mismatch"):
        _sme_select_records({"physical": physical}, SME_RULES, context())


def test_legal_part_two_cannot_masquerade_as_part_one():
    assert _legal_entities__selected_member(("release_I.xlsx", "release_II.xlsx")) == "release_I.xlsx"
    with pytest.raises(ValueError) as failure:
        _legal_entities__selected_member(("release_II.xlsx",))
    assert failure.value.code=='fns.source.source_only_part_ii_present'


def test_standard_archive_recipe_selects_part_one_before_decoding():
    from stratbox.core.formats.archives.members import zip_bytes
    from stratbox.sdk import StrategyBox
    day, _, indicators, kinds = FORM_EPOCHS[-1]
    data = form_workbook(indicators, kinds)
    original = Material(zip_bytes({"release_I.xlsx": data, "release_II.xlsx": b"Unavailable workbook bytes",
        "readme.txt": b"Publication companion"}), "application/zip", "fns.1yur")
    with StrategyBox() as box:
        result = box.invoke("operation.series.extract_archive", target="fns.1yur",
            inputs={"material": original, "issue": {"as_of": day.isoformat()}},
            parameters={"format": "zip", "as_of": day.isoformat()})
        assert result.outcome == "succeeded", result.diagnostics
        value = result.output("dataset")
        assert value.rows and all("member=release_I.xlsx" in row["evidence_ref"] for row in value.rows)
        assert any("release_II.xlsx" in finding for finding in value.assessment.findings)
        assert value.semantics['archive_coverage'] == 'selected_members_verified'
        assert value.semantics['archive_identity'] == original.identity.sha256
        assert original.identity in value.lineage
        assert value.source_uses[0].coordinate.issue_id == day.isoformat()


def test_reviewed_sparse_2019_release_retains_geography_and_excluded_kind_evidence():
    from io import BytesIO
    import openpyxl
    from stratbox.domains.russia.fns.common.mappings import KINDS
    kinds = tuple(KINDS)[:33]
    book = openpyxl.load_workbook(BytesIO(form_workbook((1, 12), " ".join(kinds))))
    for kind in kinds:
        sheet = book[kind]
        row = next(index for index in range(1, sheet.max_row + 1) if sheet.cell(index, 1).value == "53")
        sheet.cell(row, 2, "Новгородская область")
        if kind != "1000":
            sheet.delete_rows(row)
    output = BytesIO()
    book.save(output)
    ctx = context(as_of="2019-06-01")
    physical = workbook_decode({"material": Material(output.getvalue())}, None, ctx)["physical"]
    tables = _legal_entities_select_tables({"physical": physical}, LEGAL_RULES, ctx)["tables"]
    value = _legal_entities_interpret({"tables": tables}, LEGAL_RULES, ctx)["dataset"]
    assert {row["source_legal_kind"] for row in value.rows} == {"1000"}
    assert len(value.semantics["coverage"]["excluded_incomplete_kind_sheets"]) == 32
    assert len(tables.tables[0].sheets) > 33
    with pytest.raises(ValueError):
        _legal_entities_interpret({"tables": tables, "issue": "2019-07-01"}, LEGAL_RULES, ctx)


def test_source_dataset_roundtrip_preserves_native_fields_exact_values_and_evidence():
    from stratbox.core.commands.serialization import value_decode, value_encode
    value = sme_value()
    encoded_value = value_encode({"value": value}, None, context())["representation"]
    replay = value_decode({"representation": encoded_value}, None, context())["value"]
    assert replay == value and replay.identity == value.identity
    assert replay.assessment == value.assessment
    assert replay.source_uses == value.source_uses and value.source_uses
    use = replay.source_uses[0]
    assert use.qualification == "domain_validated"
    assert use.coordinate.source_id == "fns.sme" and use.coordinate.issue_id == "2026-11-10"
    assert len(use.coordinate.layout_identity) == len(use.coordinate.semantic_identity) == 64
    assert use.coordinate.material_identity in value.lineage


def test_stock_change_never_promotes_unknown_event_accumulation_to_stock():
    from stratbox.core.commands.calculations import calculate_change
    from stratbox.shared.errors.failures import ExecutionFailure
    from stratbox.domains.russia.fns.calculations.stock_change import STOCK_CHANGE
    from stratbox.shared.data.datasets.models import SourceDataset
    before = sme_value(date(2026, 10, 10))
    after = sme_value(date(2026, 11, 10))
    history = SourceDataset("fns.sme", (*before.rows, *after.rows))
    result = calculate_change({"observations": history}, STOCK_CHANGE.settings, context())["dataset"]
    assert result.rows and all(row["value"] == 0 for row in result.rows)
    assert all(row["measure_kind"] == "net_change" and row["period_kind"] == "interval"
        and row["period"] == ("2026-10-10", "2026-11-10") for row in result.rows)
    unresolved = replace(history, rows=tuple({**row, "measure_kind": "count"} for row in history.rows))
    with pytest.raises(ExecutionFailure, match="measure_kind_mismatch"):
        calculate_change({"observations": unresolved}, STOCK_CHANGE.settings, context())


def test_sme_independent_six_way_check_survives_absent_subtotals():
    from stratbox.domains.russia.fns.methods.validation.sme import reconcile

    source = fixture(count=1)[0]
    del source['cnt_ul_total'], source['cnt_ip_total']
    components = {key: 1 for key in SME_RULES.counters if not key.endswith('total')}
    source.update(components, cnt_total=999)
    with pytest.raises(ValueError, match='counter_total_inconsistent'):
        sme_value(payload=encoded([source]))
    checks = {item.identity: item for item in reconcile({**components, 'cnt_total': 999})}
    total = checks['total_from_six']
    assert (total.status, total.candidate, total.published, total.basis) == ('conflict', 6, 999, 'direct_six')
    assert all(origin == 'published' for _, _, origin in total.operands)
    assert checks['cnt_ul_total'].candidate == checks['cnt_ip_total'].candidate == 3
    source['cnt_total'] = 6
    dataset = sme_value(payload=encoded([source]))
    assert {row['metric'] for row in dataset.rows} == set(components) | {'cnt_total'}
    assert dataset.assessment.status == 'partial'
    components['cnt_ip_micro'] = 0
    assert reconcile({**components, 'cnt_total': 5})[-1].status == 'verified'
    del components['cnt_ip_micro']
    assert reconcile(components)[-1].status == 'unverified'
    hidden = reconcile(components, protected={'cnt_ip_micro'})
    assert hidden[-1].status == 'unverified' and hidden[-1].candidate is None


@pytest.mark.parametrize('day, expected', [
    ('2013-04-01', 'A'), ('2013-05-01', 'B'), ('2019-02-01', 'B'),
    ('2019-03-01', 'C1'), ('2021-01-01', 'C1'), ('2021-02-01', 'C2'),
    ('2023-01-01', 'C2'), ('2023-02-01', 'C3'), ('2026-12-01', 'C3'),
])
def test_reviewed_layout_boundaries(day, expected):
    from stratbox.domains.russia.fns.common.mappings import epoch
    assert epoch(day) == expected


def test_selective_legal_extraction_equals_projection_and_does_not_read_other_kinds():
    from stratbox.domains.russia.fns.methods.tables.legal_entities import decode_part_one
    day, _, indicators, kinds = FORM_EPOCHS[-1]
    material = Material(form_workbook(indicators, kinds), source_id=LEGAL_RULES.source_id)
    full_context = context(as_of=day.isoformat())
    filtered_context = context(as_of=day.isoformat(), fields=('c08_1000',))
    results = []
    for ctx in (full_context, filtered_context):
        physical = decode_part_one({'material': material}, LEGAL_RULES, ctx)['physical']
        tables = _legal_entities_select_tables({'physical': physical}, LEGAL_RULES, ctx)['tables']
        results.append(_legal_entities_interpret({'tables': tables}, LEGAL_RULES, ctx)['dataset'])
    full, selected = results
    assert '1131' in physical.workbook.sheet_inventory
    assert '1131' not in {sheet.name for sheet in physical.workbook.sheets}
    assert selected.rows == tuple(row for row in full.rows if row['metric'] == 'c08_1000')
    assert set(selected.semantics['control_fields']) == {'c08_1100', 'c08_1200'}
    assert selected.semantics['coverage']['selected_complete']
    assert all(check['status'] == 'verified' for check in selected.semantics['controls'])
    assert selected.rows[0]['source_column'] == 4 and selected.rows[0]['source_row'] == 11
    assert selected.rows[0]['source_caption']


def test_legal_geometry_rejects_bad_caption_and_evidences_disputed_region():
    from io import BytesIO
    import openpyxl
    day, _, indicators, kinds = FORM_EPOCHS[-1]
    ctx = context(as_of=day.isoformat(), fields=('c01_1000',))
    book = openpyxl.load_workbook(BytesIO(form_workbook(indicators, kinds)))

    def read():
        buffer = BytesIO()
        book.save(buffer)
        physical = workbook_decode({'material': Material(buffer.getvalue())}, None, ctx)['physical']
        tables = _legal_entities_select_tables({'physical': physical}, LEGAL_RULES, ctx)['tables']
        return _legal_entities_interpret({'tables': tables}, LEGAL_RULES, ctx)['dataset']

    book['01'].cell(1, 3, 5)
    result = read()
    disputed = [row for row in result.rows if row['control_status'] == 'disputed']
    assert len(disputed) == 1 and disputed[0]['region_code'] == '01'
    assert any(item['code'] == 'orientation' and item['actual'] == 1 and item['expected'] == 5
               for item in result.semantics['controls'])
    book['1000'].cell(6, 3, 'Registration entries')
    with pytest.raises(ValueError, match='indicator_number_row_unresolved'):
        read()
    with pytest.raises(ValueError, match='multiple_part_i'):
        _legal_entities__selected_member(('release_I.xlsx', 'release_I.xlsx'))


def test_new_issue_cannot_inherit_changed_layout():
    _, _, _, kinds = FORM_EPOCHS[-1]
    ctx = context(as_of='2027-01-01')
    physical = workbook_decode({'material': Material(form_workbook((1, 77, 12), kinds))}, None, ctx)['physical']
    tables = _legal_entities_select_tables({'physical': physical}, LEGAL_RULES, ctx)['tables']
    with pytest.raises(ValueError, match='source_metric_code_inconsistent'):
        _legal_entities_interpret({'tables': tables}, LEGAL_RULES, ctx)

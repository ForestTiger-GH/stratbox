"""Display pagination and lifecycle query completeness remain independent."""
from datetime import datetime, date, timezone
import json
from stratbox.sdk import StrategyBox
from stratbox.shared.data.lifecycle import KnowledgeCut, BasisUseRecord, BasisPage, CurrentnessAssessment
from stratbox.shared.data.processing.basis import BasisKey, BasisUse
from stratbox.shared.data.qualifications import ScopeRef
from stratbox.shared.data.state_evidence import AcceptedUseRef

NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)


def test_basis_machine_view_never_discloses_method_locators():
    use = BasisUse('method', BasisKey('method', 'stratbox.domains.example:implementation'),
        'exact-code-identity', 'executed_method', ScopeRef('source', 'example'))
    ref = AcceptedUseRef('stream', 'accepted', 'value')
    page = BasisPage((BasisUseRecord(ref, use, 1, 0),), KnowledgeCut('stream', 1, 0), None, 1, 100)
    with StrategyBox() as box:
        view = box.describe_lifecycle(page)
    assert 'stratbox.domains.example' not in json.dumps(view)
    assert view['basis'][0]['exact_identity'] == 'exact-code-identity'
    assert view['source_complete'] is True


def test_currentness_machine_view_keeps_exact_scope_cut_and_incomplete_query():
    ref = AcceptedUseRef('stream', 'accepted', 'value')
    result = CurrentnessAssessment(ref, 'unknown', KnowledgeCut('stream', 7, 0), NOW,
        ScopeRef('source', 'example'), 'latest', ('change_query_incomplete',), complete=False)
    with StrategyBox() as box:
        view = box.describe_lifecycle(result)
    assert view['status'] == 'unknown'
    assert view['knowledge_cut']['sequence'] == 7
    assert view['source_complete'] is False
    assert view['reasons'] == ['change_query_incomplete']


def test_expected_calendar_display_reports_omitted_issues_without_changing_closure():
    with StrategyBox() as box:
        expected = box.sources.expectations('cbr.reporting_forms.f102', date_from=date(2025, 1, 1),
            date_to=date(2025, 12, 1), evaluated_at=NOW)
        view = box.describe_lifecycle(expected, limit=2)
    assert len(view['issues']) == 2
    assert view['view_pages']['issues']['total'] == len(expected.issues)
    assert view['view_pages']['issues']['next_offset'] == 2
    assert view['source_complete'] == expected.closed

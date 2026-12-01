"""Supersession views expose exact opaque references under display bounds."""
from datetime import datetime, timezone
import json

import pytest

from stratbox.sdk.machine_lifecycle import lifecycle_view
from stratbox.shared.data.lifecycle import CurrentnessAssessment, KnowledgeCut
from stratbox.shared.data.qualifications import ScopeRef
from stratbox.shared.data.state_evidence import AcceptedUseRef

NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)
OLD = AcceptedUseRef('stream', 'accepted-old', 'old-value')
NEW = AcceptedUseRef('stream', 'accepted-new', 'new-value')
CUT = KnowledgeCut('stream', 12, 0)
SCOPE = ScopeRef('source', 'example.series')


def test_superseded_view_contains_exact_terminal_reference_and_query_cost_only():
    assessment = CurrentnessAssessment(OLD, 'superseded', CUT, NOW, SCOPE, 'latest',
        ('qualified_scientific_successor',), ('result-transition',), True, 9, 1200, successor=NEW)
    view = lifecycle_view(assessment)
    assert view['successor'] == {'stream_id': NEW.stream_id,
        'accepted_value_id': NEW.accepted_value_id, 'value_identity': NEW.value_identity}
    assert view['accepted_use']['accepted_value_id'] == OLD.accepted_value_id
    assert view['source_complete'] is True and view['view_truncated'] is False
    assert view['scanned'] == 9 and view['bytes_read'] == 1200
    assert view['qualification_only'] is False
    encoded = json.dumps(view)
    assert not any(token in encoded for token in ('method_locator', 'source_locator', 'payload', 'observations'))


def test_incomplete_resolution_and_display_truncation_cannot_invent_a_successor():
    assessment = CurrentnessAssessment(OLD, 'unknown', CUT, NOW, SCOPE, 'latest',
        ('supersession_scan_limit', 'unresolved_terminal'), complete=False, scanned=2, bytes_used=800)
    view = lifecycle_view(assessment, limit=1)
    assert view['successor'] is None and view['source_complete'] is False
    assert view['view_truncated'] is True and view['query_cursor'] is None
    assert view['view_pages']['reasons']['total'] == 2
    assert view['view_pages']['reasons']['next_offset'] == 1
    assert view['scanned'] == 2 and view['bytes_read'] == 800


def test_historical_view_retains_its_own_occurrence_without_a_successor():
    assessment = CurrentnessAssessment(OLD, 'historical', CUT, NOW, SCOPE, 'pinned',
        ('exact_historical_basis',), complete=True, scanned=4, bytes_used=600)
    view = lifecycle_view(assessment)
    assert view['policy'] == 'pinned' and view['status'] == 'historical'
    assert view['successor'] is None and view['accepted_use']['value_identity'] == OLD.value_identity


def test_successor_metadata_obeys_the_same_output_byte_limit():
    assessment = CurrentnessAssessment(OLD, 'superseded', CUT, NOW, SCOPE, 'latest',
        complete=True, successor=NEW)
    with pytest.raises(ValueError, match='evidence.page_limit'):
        lifecycle_view(assessment, max_bytes=256)

"""Canonical fulfillment groups verify witness occurrences at publication."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import DomainCatalog
from stratbox.sdk import StrategyBox
from stratbox.shared.data.expectations import CoverageObservation
from stratbox.shared.errors import StratboxValueError
from tests.core_target.test_fulfillment import ACTION, EXPECTATION, MEMBERS, catalog


def test_fulfillment_group_cannot_claim_a_missing_witness():
    with StrategyBox(catalog=catalog('require_complete'), domains=DomainCatalog({})) as box:
        with box.invoke(ACTION, inputs={'expected': EXPECTATION,
                'observed': CoverageObservation(MEMBERS, True)}) as result:
            record, = result.fulfillment().records
            witness, = record.witnesses
            forged = replace(record, witnesses=(replace(witness, accepted_value_id='missing'),))
            store = box.session.store
            before = store.journal.checkpoint()
            with pytest.raises(StratboxValueError, match='evidence.commit_conflict'):
                store.acceptance.commit_acceptance(commit_id='invalid-fulfillment', records=(),
                    run_id=result.run_id, scope_id=record.scope_id,
                    data={'action_id': record.action_id, 'outcome': result.outcome,
                          'fulfillment_role': 'final', 'fulfillment': (forged,)})
            assert store.journal.checkpoint() == before
            assert store.validate_integrity()

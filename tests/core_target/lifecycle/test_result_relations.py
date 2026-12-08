"""Scientific slot guards, bounded derivative indexes and rehashed corruption."""
from dataclasses import replace
from datetime import date, timedelta, datetime, timezone
from decimal import Decimal

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.lifecycle import _ReadBudget
from stratbox.core.storage.evidence.objects import encode
from stratbox.core.storage.evidence.result_relations import _scientific_slot
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.lifecycle import CurrentnessRequest,ImpactRequest
from tests.integration.standard_routes.test_result_supersession import _snapshot,_produce,_commit,_dependent,SCOPE


def _body(**changes):
    row={'metric':'balance','measure_kind':'stock','quantity_kind':'stock','unit':'RUB','scale':Decimal(1),
        'period_kind':'as_of','period':'2026-02-01','frequency':'monthly','basis':'reported','value_basis':'reported',
        'subject_namespace':'bank','subject':'100','dimensions':{},'perimeter':'individual',
        'definition_identity':'balance-v1','methodology_identity':'stock-v1','reference_identity':'bank100-v1',
        'value':Decimal(100),'value_status':'reported',**changes}
    return SourceDataset('fixture.science',(row,),issue_id='2026-02')


def _meter(journal,scans=100000):
    meter=_ReadBudget(journal._backend.objects,32*1024**2);meter.result_scan_limit=scans
    return meter


@pytest.mark.parametrize('changes',(
    {'quantity_kind':'flow'}, {'value_basis':'cumulative'}, {'definition_id':'other-definition'},
    {'period_kind':'interval','period':('2026-01-01','2026-02-01'),'period_start':'2025-01-01'},
    {'period_kind':'interval','period':'2026-01','period_start':'2026-02-01','period_end':'2026-02-28'},
    {'dimensions':{'bank':'100'},'bank':'200'},
    {'dimensions':(('bank','100'),('bank','200'))},
))
def test_preferred_aliases_cannot_hide_conflicting_scientific_coordinates(changes):
    with StrategyBox() as box:
        with pytest.raises(ValueError,match='authority_query_invalid'):
            _scientific_slot(_body(**changes),_meter(box.session.store))


def test_unknown_extra_axes_are_retained_but_value_and_provenance_do_not_define_slot():
    with StrategyBox() as box:
        journal=box.session.store
        original=_scientific_slot(_body(region='north'),_meter(journal))
        revised=_scientific_slot(_body(region='north',value=Decimal(150),value_status='derived',
            evidence_ref='different-proof',raw_token='150'),_meter(journal))
        other=_scientific_slot(_body(region='south'),_meter(journal))
        assert original==revised and original!=other


def test_duplicate_scientific_grain_cannot_be_hidden_by_value_or_evidence():
    with StrategyBox() as box:
        body=_body();duplicate=replace(body,rows=(*body.rows,{**body.rows[0],'value':Decimal(150),'evidence_ref':'other'}))
        with pytest.raises(ValueError,match='authority_query_invalid'):
            _scientific_slot(duplicate,_meter(box.session.store))


def test_larger_explicit_scan_budget_supports_fifteen_thousand_known_rows():
    with StrategyBox() as box:
        body=_body();first=date(2000,1,1)
        body=replace(body,rows=tuple({**body.rows[0],'period':(first+timedelta(days=index)).isoformat()}
            for index in range(15000)))
        small=_meter(box.session.store,10000)
        with pytest.raises(ValueError,match='scan_limit'):_scientific_slot(body,small)
        assert small.result_scan_used==0
        large=_meter(box.session.store,20000)
        assert _scientific_slot(body,large) and large.result_scan_used==15000


def test_missing_readonly_incoming_index_returns_explicit_unknown(tmp_path):
    path=tmp_path/'journal'
    with StateEvidenceStore.open(path) as journal,StrategyBox(store=journal) as box:
        snapshot=_snapshot(box);_,old=_produce(box,snapshot,100);_,new=_produce(box,snapshot,150)
        _commit(box,old,new)
        journal._backend._db.execute('DROP INDEX changes_result_incoming')
    with StateEvidenceStore.checkpoint_view(path) as journal:
        answer=journal.evidence.currentness(CurrentnessRequest(old,SCOPE,journal.evidence.knowledge_cut(),datetime.now(timezone.utc)))
        assert answer.status=='unknown' and answer.successor is None
        assert answer.reasons==('result_relation_index_unavailable',)


def test_rehashed_relation_cannot_substitute_a_different_scientific_slot():
    with StrategyBox() as box:
        snapshot=_snapshot(box);_,old=_produce(box,snapshot,100);_,new=_produce(box,snapshot,150)
        _,unrelated=_produce(box,snapshot,200,changes={'unit':'USD'})
        event,_=_commit(box,old,new);journal=box.session.store
        forged=replace(event,candidate_identity=unrelated.value_identity,evidence=unrelated,replacement=unrelated)
        proof=journal._backend.objects.put('lifecycle.change',forged)
        journal._backend._root('change',event.change_id,proof)
        journal._backend._db.execute('UPDATE change_observations SET identity=?,proof_ref=?,evidence_id=? WHERE change_id=?',
            (fingerprint(forged),encode(proof),unrelated.accepted_value_id,event.change_id))
        with pytest.raises(ValueError,match='ledger_corrupt'):journal.lifecycle.resolve_change(forged)
        with pytest.raises(ValueError,match='ledger_corrupt'):journal.validate_integrity()


def test_nested_successor_resolution_obeys_total_scan_and_byte_budgets():
    with StrategyBox() as box:
        snapshot=_snapshot(box);refs=[_produce(box,snapshot,amount)[1] for amount in (100,150,200)]
        _commit(box,refs[0],refs[1]);_commit(box,refs[1],refs[2])
        for scans,size in ((2,1024**2),(1000,1024),(1000,1024**2)):
            result=box.evidence.currentness(CurrentnessRequest(refs[0],SCOPE,box.evidence.knowledge_cut(),
                datetime.now(timezone.utc),max_scan=scans,max_bytes=size))
            assert result.scanned<=scans and result.bytes_used<=size
            if result.status=='superseded':assert result.successor==refs[2] and result.complete
            else:assert result.status=='unknown' and result.successor is None


def test_result_supersession_impact_pages_start_at_exact_old_result():
    with StrategyBox() as box:
        snapshot=_snapshot(box)
        old_result,old=_produce(box,snapshot,100)
        dependent_result,dependent=_dependent(box,snapshot,old)
        new_result,new=_produce(box,snapshot,150)
        event,committed=_commit(box,old,new)
        request=ImpactRequest(event.change_id,box.evidence.knowledge_cut(),max_nodes=1,
            max_edges=100,max_bytes=1024**2)
        found={};pages=0
        while True:
            page=box.evidence.impact(request);pages+=1
            assert page.scanned<=request.max_edges and page.bytes_used<=request.max_bytes
            assert not set(found)&{item.accepted_use for item in page.affected}
            found.update((item.accepted_use,item) for item in page.affected)
            if page.complete:break
            assert page.cursor is not None and pages<8
            request=replace(request,cursor=page.cursor)
        assert pages==2 and set(found)=={old,dependent} and new not in found
        assert found[old].depth==0 and found[dependent].depth==1
        for result in (old_result,dependent_result,new_result,committed):result.close()
        box.state.advance(max_pages=32)
        # The canonical owner protects an upstream occurrence while an active
        # consumer depends on it; there is no retired/live-edge exception.
        with pytest.raises(ValueError,match='retention_protected'):
            box.session.store.retire_accepted((old,))

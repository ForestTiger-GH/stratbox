"""Synthetic trusted-writer fixtures for canonical source witness invariants."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.lifecycle import ChangeObservation, CurrentnessRequest, ChangeQuery
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.processing.basis import BasisKey, BasisUse, BasisManifest, source_asset_basis
from stratbox.shared.data.qualifications import ScopeRef, QualificationClaim, QualificationSubject, RuleRef
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.identity import ByteIdentity


NOW=datetime(2026,12,1,tzinfo=timezone.utc)
SCOPE=ScopeRef('source','fixture.source')
RULE=RuleRef('fixture.attribution','attribution-v1')


def observe(journal,name,content,second):
    identity=ByteIdentity(fingerprint(content),len(content))
    acquired_at=NOW+timedelta(seconds=second)
    evidence=FetchEvidence('fixture.request',acquired_at,200,identity)
    evidence_identity=fingerprint(evidence)
    method=BasisUse('method',BasisKey('method','fixture.acquire'),'v1','acquisition',SCOPE)
    journal.acceptance.commit_acceptance(commit_id=name+'.acquired',run_id='synthetic-writer',records=({
        'accepted_value_id':name+'.acquired','value_identity':evidence_identity,'output_name':'evidence',
        'producer_action_id':'command.fixture.acquire','producer_authority':'acquisition',
        'acquisition_evidence_id':evidence_identity,'basis_manifest':BasisManifest((method,)),
        'basis_complete':True,'basis_cut':journal.evidence.knowledge_cut(),
        'observation':{'material_identity':identity,'observed_at':acquired_at,'acquisition_evidence':evidence}},))
    acquired=AcceptedUseRef(journal.journal.stream_id,name+'.acquired',evidence_identity)
    source=SourceUse(SourceCoordinate(source_id=SCOPE.key,asset_id='asset',material_identity=identity),
        'source','observed')
    asset=source_asset_basis(source,representation='application/zip',scope=SCOPE)
    data=BasisUse('data',BasisKey('data','fixture.acquisition'),evidence_identity,'evidence',SCOPE,acquired)
    manifest=BasisManifest((asset,data))
    value_identity=fingerprint(('identified',name,identity))
    claim=QualificationClaim('source_attribution',QualificationSubject(value_identity,pending_member='material'),
        SCOPE,RULE,manifest.identity,'pass',journal._backend.objects.put('proof.fixture',('attribution',name)))
    journal.acceptance.commit_acceptance(commit_id=name,run_id='synthetic-writer',records=({
        'accepted_value_id':name,'value_identity':value_identity,'output_name':'material',
        'producer_action_id':'command.fixture.identify','producer_authority':'none',
        'trusted_source_uses':(source,),'basis_manifest':manifest,'basis_complete':True,
        'basis_cut':journal.evidence.knowledge_cut(),'dependency_uses':(acquired,),
        'qualification_claims':(claim,),'change_receipts':((asset.subject_key,SCOPE,RULE.identity),)},))
    return AcceptedUseRef(journal.journal.stream_id,name,value_identity),asset,acquired


def transition(journal,old,new,name='change'):
    previous,old_asset,_=old
    candidate,asset,_=new
    return ChangeObservation(name,'source_revision_observed',asset.subject_key,SCOPE,
        old_asset.exact_identity,asset.exact_identity,candidate,NOW+timedelta(seconds=100),RULE.identity,
        previous_evidence=previous)


def current(journal,reference,**options):
    return journal.evidence.currentness(CurrentnessRequest(reference,SCOPE,journal.evidence.knowledge_cut(),
        NOW+timedelta(seconds=100),**options))


def test_qualified_competing_editions_require_exact_transition_and_allow_observed_reversion():
    with StateEvidenceStore.memory() as journal:
        old=observe(journal,'old',b'A',1)
        assert current(journal,old[0]).status=='current'
        new=observe(journal,'new',b'B',2)
        assert current(journal,old[0]).reasons==('observed_source_editions_not_reconciled',)
        assert current(journal,new[0]).status=='unknown'
        journal.lifecycle.observe_change(transition(journal,old,new))
        assert current(journal,old[0]).status=='stale'
        assert current(journal,new[0]).status=='current'
        assert current(journal,old[0],policy='pinned').status=='historical'
        # A historical acquisition of A cannot prove a new B -> A observation.
        with pytest.raises(ValueError,match='authority_query_invalid'):
            journal.lifecycle.observe_change(transition(journal,new,old,'forged-reversion'))
        again=observe(journal,'again',b'A',3)
        journal.lifecycle.observe_change(transition(journal,new,again,'observed-reversion'))
        assert current(journal,again[0]).status=='current'
        assert current(journal,old[0]).status=='current'


def test_fresh_same_byte_reversion_requires_its_own_observation_reconciliation():
    with StateEvidenceStore.memory() as journal:
        old=observe(journal,'old',b'A',1)
        new=observe(journal,'new',b'B',2)
        journal.lifecycle.observe_change(transition(journal,old,new,'first-transition'))
        assert current(journal,new[0]).status=='current'
        # A further observation of the current content supplies no new change
        # obligation and must not force scientific reprocessing.
        observe(journal,'same-current-content',b'B',3)
        assert current(journal,new[0]).status=='current'
        # This is a new observation of A, distinct from the old A witness
        # already covered by A -> B. Identity-set closure alone loses it.
        again=observe(journal,'fresh-reverted-content',b'A',4)
        assert current(journal,new[0]).status=='unknown'
        assert current(journal,again[0]).status=='unknown'
        journal.lifecycle.observe_change(transition(journal,new,again,'fresh-reversion'))
        assert current(journal,new[0]).status=='stale'
        assert current(journal,again[0]).status=='current'
        assert current(journal,old[0]).status=='current'


def test_replaying_an_old_transition_cannot_overwrite_a_newer_observed_head():
    with StateEvidenceStore.memory() as journal:
        old=observe(journal,'old',b'A',1)
        new=observe(journal,'new',b'B',2)
        first=transition(journal,old,new,'first-transition')
        journal.lifecycle.observe_change(first)
        again=observe(journal,'fresh-reverted-content',b'A',3)
        journal.lifecycle.observe_change(transition(journal,new,again,'fresh-reversion'))
        assert current(journal,new[0]).status=='stale'
        assert current(journal,again[0]).status=='current'
        before=journal.evidence.knowledge_cut()
        # A new caller ID/time does not make B@2 a new observation after A@3.
        stale=replace(first,change_id='late-old-transition',
            observed_at=NOW+timedelta(seconds=200))
        with pytest.raises(ValueError,match='authority_query_invalid'):
            journal.lifecycle.observe_change(stale)
        assert journal.evidence.knowledge_cut()==before
        assert current(journal,new[0]).status=='stale'
        assert current(journal,again[0]).status=='current'


@pytest.mark.parametrize('mutation',[
    lambda event,old,new:replace(event,previous_evidence=None),
    lambda event,old,new:replace(event,previous_evidence=new[0]),
    lambda event,old,new:replace(event,previous_identity='unproved-edition'),
    lambda event,old,new:replace(event,observed_at=NOW),
    lambda event,old,new:replace(event,effective_at=NOW),
])
def test_source_change_refuses_unproved_old_witness_and_chronology(mutation):
    with StateEvidenceStore.memory() as journal:
        old=observe(journal,'old',b'A',1);new=observe(journal,'new',b'B',2)
        before=journal.evidence.knowledge_cut()
        with pytest.raises(ValueError,match='authority_query_invalid'):
            journal.lifecycle.observe_change(mutation(transition(journal,old,new),old,new))
        assert journal.evidence.knowledge_cut()==before


def test_source_change_retains_both_exact_witnesses_after_retirement_and_reopen(tmp_path):
    path=tmp_path/'journal'
    with StateEvidenceStore.open(path) as journal:
        old=observe(journal,'old',b'A',1);new=observe(journal,'new',b'B',2)
        event=transition(journal,old,new)
        journal.lifecycle.observe_change(event)
        journal.journal.register_consumer('source-state');journal.journal.acknowledge('source-state',journal.journal.read_page())
        journal.retire_accepted((old[0],new[0],old[2],new[2]))
        journal.validate_integrity()
        # Collection may discard the old acceptance groups, while change roots
        # keep both records and exact acquisition evidence reachable.
        journal.journal.acknowledge('source-state',journal.journal.read_page(after=5))
        tail=journal.evidence.knowledge_cut().sequence
        journal.journal.archive(tail);journal.journal.prune(tail)
        journal.collect_objects(max_scan=10000,max_read_bytes=16*1024**2)
    with StateEvidenceStore.open(path) as journal:
        assert journal.lifecycle.resolve_change(event).change==event
        assert journal.evidence.changes(ChangeQuery(event.subject_key)).records[0].change==event
        journal.validate_integrity()


def test_competing_source_scan_charges_every_indexed_candidate_and_total_proof_budget():
    with StateEvidenceStore.memory() as journal:
        old=observe(journal,'old',b'A',1);new=observe(journal,'new',b'B',2)
        result=current(journal,old[0],max_scan=8,max_bytes=1024**2)
        assert result.status=='unknown' and result.scanned<=8 and result.bytes_used<=1024**2
        result=current(journal,old[0],max_scan=100,max_bytes=1024)
        assert result.status=='unknown' and result.bytes_used<=1024

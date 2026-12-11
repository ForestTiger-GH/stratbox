"""Canonical basis, scoped change, cold restart and bounded impact obligations."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.processing.changes import classify_change
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.lifecycle import (
    BasisQuery, ChangeObservation, ChangeQuery, CurrentnessRequest, ImpactRequest,
)
from stratbox.shared.data.processing.basis import BasisKey, BasisUse, BasisManifest
from stratbox.shared.data.qualifications import ScopeRef, QualificationSubject, QualificationClaim, RuleRef
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery

NOW=datetime(2026,12,1,tzinfo=timezone.utc)
SCOPE=ScopeRef('series','fixture.series')
METHOD=BasisKey('method','fixture.method')
RULE='fixture.rule.v1'


def basis(identity='v1', *, key=METHOD, scope=SCOPE):
    return BasisManifest((BasisUse(key.kind,key,identity,'interpret',scope),),'build')


def accept(journal,name,*,manifest=None,deps=(),scope=SCOPE,qualified=True,receipt=False,outcome='pass',receipt_key=METHOD):
    proof=journal._backend.objects.put('proof.fixture',{'name':name})
    manifest=manifest or basis(scope=scope)
    claim=QualificationClaim('valid_observations',QualificationSubject(name,pending_member='data'),
        scope,RuleRef('fixture.valid','v1'),manifest.identity,outcome,proof)
    item=dict(accepted_value_id=name,value_identity=name,output_name='data',
        producer_action_id='command.fixture',producer_authority='validation',
        dependency_uses=deps,basis_manifest=manifest,basis_complete=True,basis_cut=journal.evidence.knowledge_cut(),
        qualification_claims=(claim,) if qualified else ())
    if receipt:item['change_receipts']=((receipt_key,scope,RULE),)
    journal.acceptance.commit_acceptance(commit_id=name,run_id='run',records=(item,))
    return AcceptedUseRef(journal.journal.stream_id,name,name)


def change(journal,evidence,*,name='change',scope=SCOPE,kind='method_changed',old='v1',new='v2'):
    value=ChangeObservation(name,kind,METHOD,scope,old,new,evidence,NOW,RULE)
    return journal.lifecycle.observe_change(value)


def current(journal,ref,*,policy='latest',scope=SCOPE,**kw):
    return journal.evidence.currentness(CurrentnessRequest(ref,scope,journal.evidence.knowledge_cut(),NOW,policy,**kw))


@pytest.mark.parametrize('durable',[False,True])
def test_exact_claim_binding_and_basis_indexes_share_atomic_commit(tmp_path,durable):
    with (StateEvidenceStore.open(tmp_path/'journal') if durable else StateEvidenceStore.memory()) as journal:
        ref=accept(journal,'result')
        claim=journal.evidence.qualifications(ref).claims[0]
        assert claim.subject.pending_member is None and claim.subject.accepted_use==ref
        assert journal.evidence.authority(AuthorityQuery('qualification_claim',fingerprint(claim),ref)).authorized
        records=journal.evidence.basis_uses(BasisQuery(accepted_use=ref)).records
        assert records[0].use==basis().uses[0]
        assert current(journal,ref).status=='current'
        assert journal.usage()['basis_uses']==1
        journal.validate_integrity()


def test_failed_group_leaves_no_basis_or_claim_prefix(monkeypatch):
    journal=StateEvidenceStore.memory()
    def fail(*args):raise OSError('injected canonical failure')
    monkeypatch.setattr(journal._backend,'_insert_fact',fail)
    with pytest.raises(OSError):accept(journal,'refused')
    assert journal.usage()['basis_uses']==journal.usage()['authority_rows']==journal.usage()['accepted_uses']==0
    assert journal.evidence.knowledge_cut().sequence==0


def test_basis_quota_refuses_before_canonical_mutation():
    journal=StateEvidenceStore.memory(max_basis_uses=1)
    accept(journal,'first')
    with pytest.raises(RuntimeError,match='capacity_exhausted'):accept(journal,'refused')
    assert journal.usage()['accepted_uses']==1 and journal.usage()['basis_uses']==1


def test_equal_content_and_stage_do_not_grant_qualification_or_currentness():
    journal=StateEvidenceStore.memory()
    ref=accept(journal,'result',qualified=False)
    assert current(journal,ref).status=='unknown'
    with pytest.raises(ValueError,match='accepted_use_missing'):
        current(journal,replace(ref,accepted_value_id='equal-but-unaccepted'))


def test_changed_method_is_stale_for_latest_and_historical_for_pinned():
    journal=StateEvidenceStore.memory()
    ref=accept(journal,'result')
    evidence=accept(journal,'evidence',receipt=True,manifest=basis('v2'))
    changed=change(journal,evidence)
    assert changed.sequence==3
    assert current(journal,ref).status=='stale'
    assert current(journal,ref,policy='pinned').status=='historical'
    assert journal.evidence.accepted_record(ref)['value_identity']=='result'
    assert journal.lifecycle.observe_change(changed.change)==changed
    with pytest.raises(ValueError,match='commit_conflict'):
        journal.lifecycle.observe_change(replace(changed.change,candidate_identity='v3'))
    assert journal.evidence.knowledge_cut().sequence==3


def test_pinned_local_basis_uses_only_its_exact_acquisition_witness(tmp_path):
    from stratbox.core.storage.filestore import LocalFileStore
    from stratbox.sdk import StrategyBox
    from stratbox.shared.data.publications import PublicationAsset

    (tmp_path / 'original.csv').write_bytes(b'period,value\n2026-01,11\n')
    with StateEvidenceStore.memory() as journal, StrategyBox(store=journal,
            providers={'filestore': LocalFileStore(tmp_path)}) as box:
        asset = PublicationAsset('fixture.series', '2026-01', 'main', 'original.csv', 'csv')
        with box.invoke('command.material.read', inputs={'location': asset}) as original:
            assert original.outcome == 'succeeded', original.diagnostics
            material = original.accepted_use('material')
            witness = original.accepted_use('evidence')
            observed_at = original.output('evidence').observed_at
        used = BasisUse('data', BasisKey('data', material.accepted_value_id), material.value_identity,
            'original', SCOPE, accepted_use=material)
        accepted = accept(journal, 'derived', manifest=BasisManifest((*basis().uses, used)), deps=(material,))
        with box.invoke('command.material.read', inputs={'location': asset}) as reread:
            assert reread.outcome == 'succeeded', reread.diagnostics
            assert reread.accepted_use('evidence') != witness

        def historical(instant, policy):
            return journal.evidence.currentness(CurrentnessRequest(accepted, SCOPE,
                journal.evidence.knowledge_cut(), instant, policy=policy))

        assert historical(observed_at, 'pinned').status == 'historical'
        assert historical(observed_at, 'as_of').status == 'historical'
        assert historical(observed_at - timedelta(microseconds=1), 'as_of').status == 'unknown'
        assert historical(datetime.now(timezone.utc), 'latest').status == 'unknown'
        box.state.advance()
        journal.retire_accepted((witness,))
        assert historical(datetime.now(timezone.utc), 'pinned').status == 'unknown'


def test_forged_change_without_competent_receipt_is_refused():
    journal=StateEvidenceStore.memory()
    ref=accept(journal,'unrelated')
    with pytest.raises(ValueError,match='authority_query_invalid'):change(journal,ref)
    assert journal.usage()['changes']==0 and journal.evidence.knowledge_cut().sequence==1


def test_invalidation_preserves_historical_fact_and_blocks_pinned_reliance():
    journal=StateEvidenceStore.memory()
    ref=accept(journal,'result')
    evidence=accept(journal,'evidence',receipt=True,manifest=basis('v2'),outcome='fail')
    change(journal,evidence,kind='qualification_invalidated',new=None)
    assert current(journal,ref).status==current(journal,ref,policy='pinned').status=='invalidated'
    assert journal.evidence.accepted_record(ref)['accepted_use_ref']==ref
    assert journal.usage()['accepted_uses_retired']==0


def test_unavailability_and_unchanged_observations_do_not_fabricate_revision_change():
    journal=StateEvidenceStore.memory()
    ref=accept(journal,'result')
    evidence=accept(journal,'evidence',receipt=True,manifest=basis('v1'))
    change(journal,evidence,name='unavailable',kind='source_unavailable',new=None)
    change(journal,evidence,name='unchanged',kind='unchanged',old='v1',new='v1')
    assert current(journal,ref).status=='current'


def test_scope_disjoint_change_does_not_invalidate_unrelated_result():
    journal=StateEvidenceStore.memory()
    scope=ScopeRef('series',SCOPE.key,('a',))
    ref=accept(journal,'result',scope=scope)
    evidence=accept(journal,'evidence',scope=ScopeRef('series',SCOPE.key,('b',)),receipt=True,manifest=basis('v2',scope=ScopeRef('series',SCOPE.key,('b',))))
    change(journal,evidence,scope=ScopeRef('series',SCOPE.key,('b',)))
    assert current(journal,ref,scope=scope).status=='current'


def test_currentness_refuses_a_cut_that_advanced_during_calculation():
    journal=StateEvidenceStore.memory()
    ref=accept(journal,'result');cut=journal.evidence.knowledge_cut()
    accept(journal,'later')
    decision=journal.evidence.currentness(CurrentnessRequest(ref,SCOPE,cut,NOW))
    assert decision.status=='unknown' and 'canonical_tail_advanced' in decision.reasons


def test_basis_paging_keeps_exact_horizon_across_later_appends_and_rejects_tamper():
    journal=StateEvidenceStore.memory()
    refs=[accept(journal,str(i)) for i in range(3)]
    query=BasisQuery(METHOD,limit=1)
    first=journal.evidence.basis_uses(query)
    accept(journal,'later')
    second=journal.evidence.basis_uses(replace(query,cursor=first.cursor))
    assert second.knowledge_cut==first.knowledge_cut
    assert second.records[0].accepted_use==refs[1]
    with pytest.raises(ValueError,match='cursor_invalid'):
        journal.evidence.basis_uses(replace(query,cursor=first.cursor[:-1]+'x'))


def test_reverse_impact_traverses_diamond_exact_occurrences_and_ignores_decoy():
    journal=StateEvidenceStore.memory()
    root=accept(journal,'root')
    def downstream(name,deps):
        return accept(journal,name,manifest=BasisManifest(tuple(BasisUse('data',BasisKey('data',dep.accepted_value_id),
            dep.value_identity,'input',SCOPE,dep) for dep in deps)),deps=deps)
    left=downstream('left',(root,));right=downstream('right',(root,))
    end=downstream('end',(left,right));decoy=accept(journal,'decoy',manifest=basis('unrelated'))
    evidence=accept(journal,'evidence',receipt=True,manifest=basis('v2'))
    changed=change(journal,evidence)
    result=journal.evidence.impact(ImpactRequest(changed.change.change_id,journal.evidence.knowledge_cut()))
    found={item.accepted_use for item in result.affected}
    assert result.complete and found=={root,left,right,end}
    assert decoy not in found
    assert len(result.affected)==4


def test_impact_finite_continuation_does_not_repeat_returned_occurrences():
    journal=StateEvidenceStore.memory()
    refs=[accept(journal,'r'+str(i)) for i in range(6)]
    evidence=accept(journal,'evidence',receipt=True,manifest=basis('v2'))
    changed=change(journal,evidence)
    request=ImpactRequest(changed.change.change_id,journal.evidence.knowledge_cut(),max_nodes=2,max_edges=100)
    seen=[]
    for _ in range(10):
        result=journal.evidence.impact(request);seen.extend(item.accepted_use for item in result.affected)
        if result.complete:break
        assert result.cursor is not None
        request=replace(request,cursor=result.cursor)
    assert result.complete and set(seen)==set(refs) and len(seen)==6


def test_cold_restart_and_checkpoint_recover_basis_claims_changes(tmp_path):
    path=tmp_path/'journal'
    with StateEvidenceStore.open(path) as journal:
        ref=accept(journal,'result');evidence=accept(journal,'evidence',receipt=True,manifest=basis('v2'))
        change(journal,evidence)
        journal.export_checkpoint(tmp_path/'saved')
    with StateEvidenceStore.open(path) as reopened, StateEvidenceStore.open(tmp_path/'saved') as saved:
        assert current(reopened,ref).status==current(saved,ref).status=='stale'
        assert reopened.evidence.basis_uses(BasisQuery(accepted_use=ref))==saved.evidence.basis_uses(BasisQuery(accepted_use=ref))
        assert reopened.evidence.changes(ChangeQuery(METHOD)).records==saved.evidence.changes(ChangeQuery(METHOD)).records
        reopened.validate_integrity();saved.validate_integrity()


def test_corrupted_index_with_valid_object_bytes_fails_closed():
    journal=StateEvidenceStore.memory()
    ref=accept(journal,'result')
    journal._backend._db.execute("UPDATE basis_uses SET exact_identity='forged' WHERE accepted_id='result'")
    with pytest.raises(ValueError,match='ledger_corrupt'):
        journal.evidence.basis_uses(BasisQuery(accepted_use=ref))
    with pytest.raises(ValueError,match='ledger_corrupt'):journal.validate_integrity()


def test_missing_previous_identity_is_initial_observation_and_equal_is_unchanged():
    journal=StateEvidenceStore.memory();evidence=accept(journal,'evidence',receipt=True,manifest=basis('v2'))
    common=dict(change_id='x',subject_key=METHOD,scope=SCOPE,evidence=evidence,observed_at=NOW,
        rule_identity=RULE,kind='method_changed')
    assert classify_change(previous_identity=None,candidate_identity='v1',**common).kind=='initial_observation'
    assert classify_change(previous_identity='v1',candidate_identity='v1',**common).kind=='unchanged'


def test_change_during_run_before_acceptance_refuses_current_assertion():
    journal=StateEvidenceStore.memory()
    evidence=accept(journal,'evidence',receipt=True,manifest=basis('v2'))
    selected_cut=journal.evidence.knowledge_cut()
    change(journal,evidence)
    proof=journal._backend.objects.put('proof.fixture',{'name':'late'})
    claim=QualificationClaim('valid_observations',QualificationSubject('late',pending_member='data'),
        SCOPE,RuleRef('fixture.valid','v1'),basis().identity,'pass',proof)
    journal.acceptance.commit_acceptance(commit_id='late',run_id='run',records=({
        'accepted_value_id':'late','value_identity':'late','output_name':'data','producer_action_id':'command.fixture',
        'producer_authority':'validation','basis_manifest':basis(),'basis_complete':True,'basis_cut':selected_cut,
        'qualification_claims':(claim,)},))
    ref=AcceptedUseRef(journal.journal.stream_id,'late','late')
    assert current(journal,ref).status=='stale'
    assert current(journal,ref,policy='pinned').status=='historical'


def test_currentness_propagates_scoped_input_invalidation_without_mutating_child():
    journal=StateEvidenceStore.memory();parent=accept(journal,'parent')
    manifest=BasisManifest((BasisUse('data',BasisKey('data','parent'),parent.value_identity,'input',SCOPE,parent),))
    child=accept(journal,'child',manifest=manifest,deps=(parent,))
    evidence=accept(journal,'evidence',receipt=True,manifest=basis('v2'),outcome='fail')
    change(journal,evidence,kind='qualification_invalidated',new=None)
    assert current(journal,child).status=='invalidated'
    assert journal.evidence.accepted_record(child)['accepted_use_ref']==child


def test_currentness_total_proof_budget_is_fail_closed_across_ancestors():
    journal=StateEvidenceStore.memory();parent=accept(journal,'parent')
    manifest=BasisManifest((BasisUse('data',BasisKey('data','parent'),parent.value_identity,'input',SCOPE,parent),))
    child=accept(journal,'child',manifest=manifest,deps=(parent,))
    decision=current(journal,child,max_bytes=2000)
    assert decision.status=='unknown' and not decision.complete
    assert 'proof_read_budget' in decision.reasons


def test_new_expected_member_affects_selection_without_fictitious_data_edge():
    journal=StateEvidenceStore.memory()
    key=BasisKey('selection','fixture.series.window')
    expected_scope=ScopeRef('series','fixture.series',('issue1','issue2'))
    selected=BasisManifest((BasisUse('selection',key,'expected-v1','history',expected_scope),))
    history=accept(journal,'history',manifest=selected,scope=expected_scope)
    proof=journal._backend.objects.put('proof.fixture',{'listing':('issue1','issue2')})
    evidence_scope=ScopeRef('series','fixture.series',('issue2',))
    claim=QualificationClaim('expected_coverage',QualificationSubject('listing',pending_member='data'),
        evidence_scope,RuleRef('fixture.valid','v1'),
        BasisManifest((BasisUse('selection',key,'issue2','history',evidence_scope),)).identity,'pass',proof)
    journal.acceptance.commit_acceptance(commit_id='listing',run_id='run',records=({
        'accepted_value_id':'listing','value_identity':'listing','output_name':'data','producer_action_id':'command.fixture',
        'producer_authority':'validation','basis_manifest':BasisManifest((BasisUse('selection',key,'issue2','history',evidence_scope),)),
        'basis_complete':True,'basis_cut':journal.evidence.knowledge_cut(),
        'qualification_claims':(claim,),'change_receipts':((key,evidence_scope,RULE),)},))
    evidence=AcceptedUseRef(journal.journal.stream_id,'listing','listing')
    changed=journal.lifecycle.observe_change(ChangeObservation('new-member','source_membership_changed',key,evidence_scope,
        None,'issue2',evidence,NOW,RULE))
    assert current(journal,history,scope=expected_scope).status=='stale'
    result=journal.evidence.impact(ImpactRequest(changed.change.change_id,journal.evidence.knowledge_cut()))
    assert result.complete and {member.accepted_use for member in result.affected}=={history}
    assert not journal.evidence.dependencies(history).edges


def test_recovery_suffix_preserves_changes_and_exact_scope_claims(tmp_path):
    with StateEvidenceStore.open(tmp_path/'live') as live:
        ref=accept(live,'result')
        live.export_checkpoint(tmp_path/'saved')
        evidence=accept(live,'evidence',receipt=True,manifest=basis('v2'))
        changed=change(live,evidence)
        with StateEvidenceStore.open(tmp_path/'saved') as saved:
            saved.import_suffix(live,after=1)
            assert current(saved,ref).status=='stale'
            assert saved.evidence.changes(ChangeQuery(METHOD)).records==(changed,)
            assert saved.usage()['basis_uses']==2
            saved.validate_integrity()


@pytest.mark.parametrize('bad',[
    {'scanned':-1},{'bytes_used':-1},{'records':('not a basis record',)},
])
def test_lifecycle_page_constructor_rejects_malformed_portable_value(bad):
    from stratbox.shared.data.lifecycle import BasisPage
    journal=StateEvidenceStore.memory()
    fields=dict(records=(),knowledge_cut=journal.evidence.knowledge_cut(),cursor=None,scanned=0,bytes_used=0)
    fields.update(bad)
    with pytest.raises(ValueError,match='query_invalid'):BasisPage(**fields)


def test_scientific_currentness_accepts_exact_physical_acquisition_ancestor():
    journal=StateEvidenceStore.memory()
    journal.acceptance.commit_acceptance(commit_id='raw',run_id='run',records=({
        'accepted_value_id':'raw','value_identity':'raw','output_name':'data','producer_action_id':'command.fetch',
        'producer_authority':'acquisition','acquisition_evidence_id':'actual-fetch',
        'basis_manifest':basis(),'basis_complete':True,'basis_cut':journal.evidence.knowledge_cut()},))
    raw=AcceptedUseRef(journal.journal.stream_id,'raw','raw')
    manifest=BasisManifest((BasisUse('data',BasisKey('data','raw'),'raw','original',SCOPE,raw),))
    child=accept(journal,'child',manifest=manifest,deps=(raw,))
    assert current(journal,child).status=='current'
    assert current(journal,raw).status=='unknown'


def test_conditional_currentness_requires_explicit_assumptions_and_reports_reliance():
    journal=StateEvidenceStore.memory()
    proof=journal._backend.objects.put('proof.fixture',{'conditional':'x'})
    claim=QualificationClaim('valid_observations',QualificationSubject('conditional',pending_member='data'),
        SCOPE,RuleRef('fixture.valid','v1'),basis().identity,'conditional',proof,('fixed-perimeter',))
    journal.acceptance.commit_acceptance(commit_id='conditional',run_id='run',records=({
        'accepted_value_id':'conditional','value_identity':'conditional','output_name':'data',
        'producer_action_id':'command.fixture','producer_authority':'validation','basis_manifest':basis(),
        'basis_complete':True,'basis_cut':journal.evidence.knowledge_cut(),'qualification_claims':(claim,)},))
    ref=AcceptedUseRef(journal.journal.stream_id,'conditional','conditional')
    assert current(journal,ref).status=='unknown'
    allowed=current(journal,ref,permitted_assumptions=('fixed-perimeter',))
    assert allowed.status=='current' and allowed.assumptions==('fixed-perimeter',)


def test_initial_observation_of_different_basis_cannot_leave_old_result_current():
    journal=StateEvidenceStore.memory();ref=accept(journal,'result')
    evidence=accept(journal,'evidence',manifest=basis('v2'),receipt=True)
    changed=change(journal,evidence,kind='initial_observation',old=None)
    assert current(journal,ref).status=='unknown'
    impact=journal.evidence.impact(ImpactRequest(changed.change.change_id,journal.evidence.knowledge_cut()))
    assert impact.complete and impact.affected[0].category=='potentially_affected'


def test_future_timestamp_on_committed_change_cannot_hide_latest_staleness():
    from datetime import timedelta
    journal=StateEvidenceStore.memory();ref=accept(journal,'result')
    evidence=accept(journal,'evidence',manifest=basis('v2'),receipt=True)
    observed=ChangeObservation('future-clock','method_changed',METHOD,SCOPE,'v1','v2',evidence,
        NOW+timedelta(days=1),RULE)
    journal.lifecycle.observe_change(observed)
    decision=current(journal,ref)
    assert decision.status=='unknown' and not decision.complete
    assert 'relevant_change_clock_not_qualified_for_latest' in decision.reasons


def test_claim_cannot_name_another_semantic_basis_at_atomic_acceptance():
    journal=StateEvidenceStore.memory()
    proof=journal._backend.objects.put('proof.fixture',{'name':'wrong-basis'})
    claim=QualificationClaim('valid_observations',QualificationSubject('value',pending_member='data'),
        SCOPE,RuleRef('fixture.valid','v1'),basis('another-method').identity,'pass',proof)
    with pytest.raises(ValueError,match='manifest_invalid'):
        journal.acceptance.commit_acceptance(commit_id='wrong-basis',run_id='run',records=({
            'accepted_value_id':'wrong-basis','value_identity':'value','output_name':'data',
            'producer_action_id':'command.fixture','producer_authority':'validation','basis_manifest':basis(),
            'qualification_claims':(claim,)},))
    assert journal.usage()['accepted_uses']==0 and journal.evidence.knowledge_cut().sequence==0


def test_neutral_decoder_ancestry_preserves_root_science_and_all_exact_dependencies():
    journal=StateEvidenceStore.memory()
    journal.acceptance.commit_acceptance(commit_id='raw',run_id='run',records=({
        'accepted_value_id':'raw','value_identity':'raw','output_name':'data','producer_action_id':'command.fetch',
        'producer_authority':'acquisition','acquisition_evidence_id':'actual-fetch',
        'basis_manifest':basis(),'basis_complete':True,'basis_cut':journal.evidence.knowledge_cut()},))
    raw=AcceptedUseRef(journal.journal.stream_id,'raw','raw')
    neutral_basis=BasisManifest((*basis().uses,
        BasisUse('data',BasisKey('data','raw'),'raw','original',SCOPE,raw)))
    decoder=accept(journal,'decoded',manifest=neutral_basis,deps=(raw,),qualified=False)
    derived_basis=BasisManifest((BasisUse('data',BasisKey('data','decoded'),'decoded','physical',SCOPE,decoder),))
    root=accept(journal,'validated',manifest=derived_basis,deps=(decoder,))
    assert current(journal,root).status=='current'
    assert current(journal,decoder).status=='unknown'
    assert journal.evidence.accepted_record(root)['qualification_claims'][0].kind=='valid_observations'


def test_unqualified_scientific_leaf_cannot_hide_behind_neutral_ancestry():
    journal=StateEvidenceStore.memory();unqualified=accept(journal,'unqualified',qualified=False)
    neutral_basis=BasisManifest((*basis().uses,
        BasisUse('data',BasisKey('data','unqualified'),'unqualified','data',SCOPE,unqualified)))
    decoder=accept(journal,'decoded',manifest=neutral_basis,deps=(unqualified,),qualified=False)
    derived_basis=BasisManifest((BasisUse('data',BasisKey('data','decoded'),'decoded','physical',SCOPE,decoder),))
    root=accept(journal,'validated',manifest=derived_basis,deps=(decoder,))
    assert current(journal,root).status=='unknown'


def test_false_control_label_without_typed_control_value_does_not_close_science():
    journal=StateEvidenceStore.memory()
    journal.acceptance.commit_acceptance(commit_id='fake-control',run_id='run',records=({
        'accepted_value_id':'fake-control','value_identity':'fake-control','output_name':'data',
        'producer_action_id':'command.fixture','producer_authority':'none','value_kind':'data.SourceDataset',
        'basis_role':'control','basis_manifest':basis(),'basis_complete':True,'basis_cut':journal.evidence.knowledge_cut()},))
    fake=AcceptedUseRef(journal.journal.stream_id,'fake-control','fake-control')
    derived_basis=BasisManifest((BasisUse('data',BasisKey('data','fake-control'),'fake-control','data',SCOPE,fake),))
    root=accept(journal,'validated',manifest=derived_basis,deps=(fake,))
    assert current(journal,root).status=='unknown'


def test_generic_representation_change_requires_exact_scoped_canonical_qualification():
    journal=StateEvidenceStore.memory();old=accept(journal,'old')
    manifest=basis('v2')
    proof=journal._backend.objects.put('proof.fixture',{'name':'rendered'})
    claim=QualificationClaim('artifact_representation',QualificationSubject('rendered',pending_member='data'),
        SCOPE,RuleRef('fixture.render','render-rule'),manifest.identity,'pass',proof)
    journal.acceptance.commit_acceptance(commit_id='rendered',run_id='run',records=({
        'accepted_value_id':'rendered','value_identity':'rendered','output_name':'data','producer_action_id':'command.render',
        'producer_authority':'none','basis_manifest':manifest,'basis_complete':True,'basis_cut':journal.evidence.knowledge_cut(),
        'qualification_claims':(claim,),'change_receipts':((METHOD,SCOPE,'render-rule'),)},))
    rendered=AcceptedUseRef(journal.journal.stream_id,'rendered','rendered')
    event=ChangeObservation('render-method','representation_changed',METHOD,SCOPE,'v1','v2',rendered,NOW,'render-rule')
    journal.lifecycle.observe_change(event)
    assert current(journal,old).status=='stale'
    journal.journal.register_consumer('source-state');journal.journal.acknowledge('source-state',journal.journal.read_page())
    journal.retire_accepted((rendered,))
    assert current(journal,old).status=='stale'
    assert current(journal,rendered).status=='unknown'
    journal.validate_integrity()


def test_unrelated_retirement_and_fact_pruning_preserve_current_retained_science():
    journal=StateEvidenceStore.memory();ref=accept(journal,'retained');unrelated=accept(journal,'unrelated')
    journal.journal.register_consumer('source-state')
    journal.journal.acknowledge('source-state',journal.journal.read_page())
    journal.retire_accepted((unrelated,))
    assert current(journal,ref).status=='current'
    journal.journal.acknowledge('source-state',journal.journal.read_page(after=2))
    journal.journal.archive(3);journal.journal.prune(3)
    assert journal.evidence.knowledge_cut().retained_floor==3
    assert current(journal,ref).status=='current'
    assert current(journal,unrelated).status=='unknown'
    journal.validate_integrity()


def test_retained_change_proof_still_marks_old_science_stale_after_fact_pruning():
    journal=StateEvidenceStore.memory();ref=accept(journal,'retained')
    evidence=accept(journal,'evidence',manifest=basis('v2'),receipt=True)
    change(journal,evidence)
    journal.journal.register_consumer('source-state');journal.journal.acknowledge('source-state',journal.journal.read_page())
    journal.journal.archive(3);journal.journal.prune(3)
    assert current(journal,ref).status=='stale'
    journal.validate_integrity()


def test_missing_retained_change_index_cannot_prove_current_after_pruning():
    journal=StateEvidenceStore.memory();ref=accept(journal,'retained')
    evidence=accept(journal,'evidence',manifest=basis('v2'),receipt=True)
    change(journal,evidence)
    journal._backend._db.execute("DELETE FROM change_observations WHERE change_id='change'")
    with pytest.raises(ValueError,match='ledger_corrupt'):current(journal,ref)
    with pytest.raises(ValueError,match='ledger_corrupt'):journal.validate_integrity()


def test_lifecycle_change_fact_cannot_bypass_canonical_index_owner():
    journal=StateEvidenceStore.memory()
    with pytest.raises(ValueError,match='reserved_event'):
        journal.journal.append(kind='lifecycle.change_observed',run_id='forged',data={'change_id':'forged'})
    with pytest.raises(ValueError,match='reserved_event'):
        journal.acceptance.commit_acceptance(commit_id='forged',run_id='forged',records=(),kind='lifecycle.change_observed')
    assert journal.evidence.knowledge_cut().sequence==0


@pytest.mark.parametrize('kind,key',[
    ('method_changed',METHOD),
    ('reference_changed',BasisKey('reference','fixture.reference')),
])
def test_fresh_execution_cut_cannot_resurrect_a_known_superseded_basis(kind,key):
    journal=StateEvidenceStore.memory()
    v1=basis('v1',key=key);v2=basis('v2',key=key)
    old=accept(journal,'old',manifest=v1)
    evidence=accept(journal,'v2-proof',manifest=v2,receipt=True,receipt_key=key)
    journal.lifecycle.observe_change(ChangeObservation('known-change',kind,key,SCOPE,'v1','v2',evidence,NOW,RULE))
    late=accept(journal,'late-old-basis',manifest=v1)
    assert journal.evidence.accepted_record(late)['basis_cut'].sequence==3
    assert current(journal,old).status==current(journal,late).status=='stale'
    assert current(journal,late,policy='pinned').status=='historical'


def test_new_source_revision_known_before_late_computation_still_blocks_latest():
    journal=StateEvidenceStore.memory()
    first=accept(journal,'source-v1');second=accept(journal,'source-v2')
    key=BasisKey('data','fixture.logical-publication')
    v1=BasisManifest((BasisUse('data',key,first.value_identity,'original',SCOPE,first),))
    v2=BasisManifest((BasisUse('data',key,second.value_identity,'original',SCOPE,second),))
    old=accept(journal,'old',manifest=v1,deps=(first,))
    evidence=accept(journal,'revision-proof',manifest=v2,deps=(second,),receipt=True,receipt_key=key)
    journal.lifecycle.observe_change(ChangeObservation('revision','source_revision_observed',key,SCOPE,
        first.value_identity,second.value_identity,evidence,NOW,RULE))
    late=accept(journal,'late',manifest=v1,deps=(first,))
    assert current(journal,old).status==current(journal,late).status=='stale'
    assert current(journal,late,policy='pinned').status=='historical'


def test_qualified_reversion_selects_exact_current_head_without_mutating_history():
    journal=StateEvidenceStore.memory();old=accept(journal,'old')
    v2=accept(journal,'v2-proof',manifest=basis('v2'),receipt=True)
    change(journal,v2)
    v1=accept(journal,'v1-proof',manifest=basis('v1'),receipt=True)
    change(journal,v1,name='reversion',old='v2',new='v1')
    assert current(journal,old).status=='current'
    assert current(journal,v2).status=='stale'
    assert journal.evidence.accepted_record(old)['basis_uses']==basis('v1').uses


def test_forked_basis_history_is_disputed_and_cannot_be_chosen_by_latest_sequence():
    journal=StateEvidenceStore.memory();old=accept(journal,'old')
    v2=accept(journal,'v2-proof',manifest=basis('v2'),receipt=True);change(journal,v2)
    v3=accept(journal,'v3-proof',manifest=basis('v3'),receipt=True)
    change(journal,v3,name='fork',old='v1',new='v3')
    late=accept(journal,'late-v3',manifest=basis('v3'))
    assert current(journal,old).status==current(journal,late).status=='disputed'
    assert current(journal,old,policy='pinned').status=='historical'


def test_edition_scoped_invalidation_blocks_old_vintage_and_allows_distinct_valid_basis():
    journal=StateEvidenceStore.memory();old=accept(journal,'old')
    evidence=accept(journal,'bad-v1-proof',manifest=basis('v1'),receipt=True,outcome='fail')
    change(journal,evidence,kind='qualification_invalidated',new=None)
    fresh=accept(journal,'fresh-v3',manifest=basis('v3'))
    assert current(journal,old,policy='pinned').status=='invalidated'
    assert current(journal,fresh).status=='current'


def test_qualification_only_checks_revocation_without_requiring_latest_temporal_basis():
    from stratbox.shared.data.qualifications import QualificationRequirement
    journal=StateEvidenceStore.memory();old=accept(journal,'old')
    v2=accept(journal,'v2-proof',manifest=basis('v2'),receipt=True);change(journal,v2)
    requirement=QualificationRequirement('valid_observations',SCOPE)
    qualified=current(journal,old,qualification_only=True,required_qualifications=(requirement,))
    assert qualified.status=='current' and qualified.qualification_only
    revoked=accept(journal,'revoked-proof',manifest=basis('v1'),receipt=True,outcome='fail')
    change(journal,revoked,name='revocation',kind='qualification_invalidated',new=None)
    blocked=current(journal,old,qualification_only=True,required_qualifications=(requirement,))
    assert blocked.status=='invalidated' and blocked.qualification_only


def test_qualification_only_local_claim_does_not_require_complete_temporal_capture():
    journal=StateEvidenceStore.memory();ref=accept(journal,'local')
    # The canonical local proof remains exact even though a full temporal
    # capture was explicitly not promised for this accepted occurrence.
    raw=journal.evidence.accepted_record(ref)
    # Construct a second admitted local claim with the weaker temporal promise.
    claim=replace(raw['qualification_claims'][0],subject=QualificationSubject('local2',pending_member='data'),
        proof_ref=journal._backend.objects.put('proof.fixture',{'name':'local2'}))
    journal.acceptance.commit_acceptance(commit_id='local2',run_id='run',records=({
        'accepted_value_id':'local2','value_identity':'local2','output_name':'data','producer_action_id':'command.local',
        'producer_authority':'validation','basis_manifest':basis(),'basis_complete':False,
        'qualification_claims':(claim,)},))
    local=AcceptedUseRef(journal.journal.stream_id,'local2','local2')
    assert current(journal,local).status=='unknown'
    assert current(journal,local,qualification_only=True).status=='current'


def test_unrelated_replacement_cannot_grant_a_product_successor_relation():
    journal=StateEvidenceStore.memory();old=accept(journal,'old')
    evidence=accept(journal,'v2-proof',manifest=basis('v2'),receipt=True)
    unrelated=accept(journal,'other-source',scope=ScopeRef('source','other'))
    event=ChangeObservation('replacement','method_changed',METHOD,SCOPE,'v1','v2',evidence,NOW,RULE,
        replacement=unrelated)
    with pytest.raises(ValueError,match='authority_query_invalid'):journal.lifecycle.observe_change(event)
    assert current(journal,old).status=='current'


def test_retired_basis_candidates_consume_raw_scan_budget_before_filtering():
    journal=StateEvidenceStore.memory();retired=[accept(journal,'r'+str(i)) for i in range(5)]
    journal.journal.register_consumer('source-state');journal.journal.acknowledge('source-state',journal.journal.read_page())
    journal.retire_accepted(retired)
    query=BasisQuery(METHOD,scan_limit=2)
    first=journal.evidence.basis_uses(query)
    assert first.records==() and first.scanned==2 and not first.complete
    second=journal.evidence.basis_uses(replace(query,cursor=first.cursor))
    assert second.records==() and second.scanned==2 and not second.complete
    last=journal.evidence.basis_uses(replace(query,cursor=second.cursor))
    assert last.records==() and last.scanned==1 and last.complete

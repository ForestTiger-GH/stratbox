"""Managed product faults at staging, reliance, delivery and projection cuts."""
from dataclasses import replace
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

import pytest

from stratbox.core.observability.projections.source_state import SourceStateIndex
from stratbox.core.storage.staging_ownership import cleanup_abandoned_staging
from stratbox.sdk.profile import LocalProfile
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.product_lifecycle import DeliveryMember, ProductAvailabilityRequest
from product_lifecycle_helpers import build_product
from tests.integration.standard_routes.test_product_delivery import _call, _intent, _multiple_product, _publish


_STAGED_MANAGED_CRASH = '''
import json,os,sys
from contextlib import contextmanager
from pathlib import Path
sys.path.insert(0,sys.argv[2])
from stratbox.sdk.profile import LocalProfile
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.shared.data.materials.carriers import Material,StagedMaterialRef
from product_lifecycle_helpers import build_originals
directory=Path(sys.argv[1])
(directory/'stages').mkdir()
with LocalProfile(directory/'profile',artifact_root=directory/'files',
        settings=ExecutionSettings(staging_directory=str(directory/'stages'))) as profile:
    with profile.box.invoke('command.archive.pack',inputs={'members':(Material(b'controlled original'),)},
            parameters={'placement':'staged','names':('original.bin',)}) as packed:
        assert packed.outcome=='succeeded',packed.diagnostics
        representation=packed.output('material')
        assert isinstance(representation,StagedMaterialRef)
        @contextmanager
        def stop_before_retained_stage(destination):
            (directory/'window.json').write_text(json.dumps({
                'staging_directory':str(profile.box.session.staging.directory),
                'identity':representation.identity.sha256,'destination':destination}))
            os._exit(79)
            yield
        profile.providers['filestore'].stage_content=stop_before_retained_stage
        build_originals(profile.box,representation,product_id='adhoc:interrupted-originals')
raise AssertionError('The staged managed retention boundary was not reached.')
'''


def test_process_death_before_staged_managed_retention_leaves_no_member_and_reclaims_private_orphan(tmp_path):
    child=subprocess.run([sys.executable,'-c',_STAGED_MANAGED_CRASH,str(tmp_path),
        str(Path(__file__).resolve().parents[2])],capture_output=True,text=True,timeout=60)
    assert child.returncode==79,child.stderr
    window=json.loads((tmp_path/'window.json').read_text())
    abandoned=Path(window['staging_directory'])
    assert abandoned.is_dir()
    caller=tmp_path/'stages'/'caller-original.bin'
    caller.write_bytes(b'caller owned input')
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        effects=profile.providers['effect_state']
        summary,=effects.page()
        pending=effects.get(summary['effect_id'])
        assert pending.status=='unknown' and pending.kind=='storage.write'
        assert pending.intent.identity.sha256==window['identity']
        assert not profile.providers['filestore'].exists(pending.intent.location)
        assert profile.box.session.store.usage()['product_editions']==0
        assert profile.box.session.store._backend._db.execute("SELECT 1 FROM accepted_uses WHERE producer IN "
            "('command.artifact.commit','command.product.bind','command.product.seal')").fetchone() is None
        cleaned=cleanup_abandoned_staging(tmp_path/'stages',max_entries=100)
        assert cleaned['removed']==1 and cleaned['busy']==0
        assert not abandoned.exists() and caller.read_bytes()==b'caller owned input'
        with profile.box.invoke('command.artifact.reconcile',inputs={'effect':pending}) as reconciled:
            assert reconciled.outcome=='succeeded',reconciled.diagnostics
            assert not reconciled.output('assessment').complete
        assert effects.get(pending.effect_id).status=='unknown'
        assert not profile.providers['filestore'].exists(pending.intent.location)
        profile.box.session.store.validate_integrity()


def test_missing_required_member_has_exact_partial_candidate_and_failed_assessment_before_seal(tmp_path):
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        product=_multiple_product(profile.box)
        before=profile.box.session.store.usage()['product_editions']
        with profile.box.invoke('command.release.assemble',inputs={
                'requirements':product.requirements,'members':product.edition.manifest.members[:1]}) as assembled:
            assert assembled.outcome=='succeeded',assembled.diagnostics
            candidate=assembled.output('candidate')
            candidate_ref=assembled.accepted_use('candidate')
            assert candidate.coverage.status=='partial'
            assert candidate.coverage.observation_closed
            assert candidate.coverage.counts.required==2 and candidate.coverage.counts.missing==1
            assert candidate.manifest.requirements.expectation==product.requirements.expectation
        with profile.box.invoke('command.product.qualify',inputs={
                'candidate':profile.box.evidence.bind(candidate_ref)}) as qualified:
            assert qualified.outcome=='succeeded',qualified.diagnostics
            assessment=qualified.output('assessment')
            assessment_ref=qualified.accepted_use('assessment')
            assert assessment.outcome=='fail' and not assessment.eligible
            assert assessment.coverage==candidate.coverage
        with profile.box.invoke('command.product.seal',inputs={
                'candidate':profile.box.evidence.bind(candidate_ref),
                'assessment':profile.box.evidence.bind(assessment_ref)}) as sealed:
            assert sealed.outcome=='failed' and 'edition' not in sealed.outputs
        assert profile.box.session.store.usage()['product_editions']==before
        assert profile.box.products.current(product.scope.slot).generation==0
        assert not any(profile.providers['effect_state'].get(item['effect_id']).kind=='product.publication'
            for item in profile.providers['effect_state'].page())
        profile.box.session.store.validate_integrity()


@pytest.mark.parametrize('damage',('changed','missing'))
def test_published_damage_blocks_delivery_until_explicit_exact_repair_without_republication(tmp_path,damage):
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        product=build_product(profile.box)
        publication=_publish(profile.box,product)
        intent=_intent(profile,product,identity='before-damage')
        _call(profile.box,'command.delivery.prepare',{'intent':intent},'intent')
        original=product.member.artifact.reference
        historical=profile.providers['effect_state'].get(original.effect_id)
        path=tmp_path/'files'/original.location
        if damage=='changed':
            path.write_bytes(b'externally modified retained content')
        else:
            path.unlink()
        availability=ProductAvailabilityRequest(product.reference,datetime.now(timezone.utc))
        assert profile.box.products.availability(availability)[0].status==damage
        with profile.box.invoke('operation.delivery.deliver',inputs={'intent':intent}) as attempted:
            assert attempted.outcome in {'succeeded','failed','unknown'},attempted.diagnostics
        record=profile.box.products.delivery(intent.delivery_id)
        assert record.receipt is None or record.receipt.outcome!='confirmed'
        assert not profile.providers['filestore'].exists(intent.members[0].destination)
        assert profile.box.products.current(product.scope.slot)==publication.current
        assert profile.box.products.value(product.reference)==product.edition
        path.unlink(missing_ok=True)
        with profile.box.invoke('command.artifact.commit',inputs={
                'material':Material(b'wrong replacement bytes'),'destination':'objects'},
                parameters={'repair_id':'wrong-repair'}) as wrong:
            assert wrong.outcome=='failed'
            assert any(item.code=='storage.confirmed_repair_basis_required' for item in wrong.diagnostics)
        assert not path.exists()
        with profile.box.invoke('command.artifact.commit',inputs={
                'material':profile.box.evidence.bind(product.member.representation),'destination':'objects'},
                parameters={'repair_id':'exact-product-repair'}) as repaired:
            assert repaired.outcome=='succeeded',repaired.diagnostics
            replacement=repaired.output('reference')
            assert replacement.identity==original.identity and replacement.location==original.location
            assert replacement.effect_id!=original.effect_id
        assert profile.providers['effect_state'].get(original.effect_id)==historical
        assert profile.box.products.availability(availability)[0].status=='available'
        confirmed=_call(profile.box,'operation.delivery.deliver',{
            'intent':_intent(profile,product,identity='after-exact-repair')},'delivery')
        assert confirmed.outcome=='confirmed'
        assert profile.box.products.current(product.scope.slot)==publication.current
        assert profile.box.session.store.usage()['product_editions']==profile.box.session.store.usage()['product_transitions']==1
        profile.box.session.store.validate_integrity()


def test_destination_change_after_managed_prepare_rejects_conditional_apply_without_overwrite(tmp_path):
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        first=build_product(profile.box)
        _publish(profile.box,first)
        original=_intent(profile,first,identity='original-delivery')
        historical=_call(profile.box,'operation.delivery.deliver',{'intent':original},'delivery')
        corrected=build_product(profile.box,value=13)
        _publish(profile.box,corrected,'corrected-publication',operation='replace')
        target=original.members[0]
        member=DeliveryMember(corrected.member.key,corrected.member.artifact,target.destination,
            target.destination_provider_scope,target.artifact.byte_identity)
        intent=replace(_intent(profile,corrected,identity='conditional-correction'),members=(member,),
            purpose='correction',prior_delivery_id=original.delivery_id,policy='replace_if_matches')
        _call(profile.box,'command.delivery.prepare',{'intent':intent},'intent')
        path=tmp_path/'files'/target.destination
        path.write_bytes(b'independent writer changed this destination after preparation')
        expected=path.read_bytes()
        outcome=_call(profile.box,'command.delivery.apply',{'intent':intent,'member':member},'outcome')
        assert outcome.status=='rejected'
        receipt=_call(profile.box,'command.delivery.aggregate',{'intent':intent,'outcomes':(outcome,)},'delivery')
        assert receipt.outcome=='rejected' and path.read_bytes()==expected
        assert profile.box.products.delivery(original.delivery_id).receipt==historical
        assert profile.box.products.current(first.scope.slot).current==corrected.reference
        profile.box.session.store.validate_integrity()


def test_projection_quota_rolls_back_its_cursor_while_pending_delivery_remains_canonical(tmp_path):
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        product=build_product(profile.box)
        _publish(profile.box,product)
        state=profile.providers['source_state']
        SourceStateIndex(state).advance(profile.box.session.store.journal, evidence=profile.box.session.store.evidence, reconcile_capacity=profile.box.session.store.capacity.reconcile_projection_capacity)
        intent=_intent(profile,product,identity='pending-through-projection-pressure')
        _call(profile.box,'command.delivery.prepare',{'intent':intent},'intent')
        _publish(profile.box,product,'withdraw-pending',operation='withdraw')
        pending=profile.box.products.delivery(intent.delivery_id)
        assert pending.receipt is None
        before=tuple(state._db.iterdump())
        checkpoint=state.checkpoint(profile.journal.stream_id)
        acknowledged=profile.journal.checkpoint().consumers['source-state']
        capacity=state.max_records
        state.max_records=state.storage_usage()['hot_records']+1
        try:
            with pytest.raises(ValueError,match='capacity_exhausted'):
                SourceStateIndex(state).advance(profile.box.session.store.journal, evidence=profile.box.session.store.evidence, reconcile_capacity=profile.box.session.store.capacity.reconcile_projection_capacity)
            assert tuple(state._db.iterdump())==before
            assert state.checkpoint(profile.journal.stream_id)==checkpoint
            assert profile.journal.checkpoint().consumers['source-state']==acknowledged
            assert profile.box.products.delivery(intent.delivery_id)==pending
            assert profile.box.session.store._backend._db.execute("SELECT 1 FROM roots WHERE owner_type='product.delivery.pending' "
                'AND owner_id=?',(intent.delivery_id,)).fetchone() is not None
            assert not profile.providers['filestore'].exists(intent.members[0].destination)
        finally:
            state.max_records=capacity
        SourceStateIndex(state).advance(profile.box.session.store.journal, evidence=profile.box.session.store.evidence, reconcile_capacity=profile.box.session.store.capacity.reconcile_projection_capacity)
        assert state.checkpoint(profile.journal.stream_id).applied_through==profile.journal.checkpoint().tail
        assert profile.box.products.delivery(intent.delivery_id)==pending
        profile.box.session.store.validate_integrity()


@pytest.mark.parametrize('forgery',('accepted-stream','physical-scope','proof-realm'))
def test_managed_member_rejects_foreign_stream_scope_or_proof_realm_without_authority_transfer(tmp_path,forgery):
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        product=build_product(profile.box)
        effects=tuple(profile.providers['effect_state'].page())
        editions=profile.box.session.store.usage()['product_editions']
        if forgery=='accepted-stream':
            representation=replace(product.member.representation,stream_id='foreign-stream')
            artifact=replace(product.member.artifact,representation=representation)
            member=replace(product.member,content=replace(product.content,stream_id='foreign-stream'),
                representation=representation,artifact=artifact)
            with profile.box.invoke('command.release.assemble',inputs={
                    'requirements':product.requirements,'members':(member,)}) as refused:
                assert refused.outcome=='failed' and not refused.outputs
                assert any(item.code=='evidence.accepted_use_invalid' for item in refused.diagnostics)
        elif forgery=='physical-scope':
            reference=replace(product.member.artifact.reference,provider_scope='foreign-provider-scope')
            with profile.box.invoke('command.product.bind',inputs={
                    'content':profile.box.evidence.bind(product.content),
                    'representation':profile.box.evidence.bind(product.member.representation),
                    'reference':reference,'key':product.member.key,'profile':product.profile}) as refused:
                assert refused.outcome=='failed' and not refused.outputs
                assert any(item.code=='product.retention_required' for item in refused.diagnostics)
        else:
            proof=profile.box.session.evidence.accepted_record(product.content)['record_ref']
            with pytest.raises(ValueError,match='product.member_invalid'):
                replace(product.member,proof_refs=(replace(proof,realm='foreign-realm'),))
        assert tuple(profile.providers['effect_state'].page())==effects
        assert profile.box.session.store.usage()['product_editions']==editions
        assert profile.box.products.current(product.scope.slot).generation==0
        assert profile.box.products.value(product.reference)==product.edition
        profile.box.session.store.validate_integrity()

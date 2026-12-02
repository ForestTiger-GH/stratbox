"""An actual mixed source/retained-member cascade through the ordinary executor."""
from collections import Counter
from datetime import datetime, timezone

from stratbox.actions.model.targets import ProductTarget
from stratbox.actions.preparation.requests import InvocationRequest
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductMemberRule, ProductPublicationPolicy, ProductScope,
)
from stratbox.shared.data.qualifications import ScopeRef
from tests.integration.standard_routes.test_lifecycle_current_work import SourceHTTP, SOURCE, PRODUCT, DAY


def test_mixed_cascade_reuses_exact_member_and_acquires_only_explicit_missing_branch(tmp_path):
    http=SourceHTTP()
    with StrategyBox(providers={'http':http,'filestore':LocalFileStore(tmp_path/'files')}) as box:
        profile=box.products.definition(PRODUCT).product_contract.profiles[0]
        product_id='adhoc:mixed.fns.product'
        rules=tuple(ProductMemberRule(MemberKey('product_content',product_id,(('role',role),)),
            role,('data.source_dataset',),target_ids=(SOURCE,),required_qualification_kinds=('valid_observations',),
            representation_profile_id=profile.profile_id) for role in ('retained','acquired'))
        contract=ProductContract(product_id,'1','fixed_scope',rules,(profile,),
            ProductPublicationPolicy(required_profiles=(profile.profile_id,)),required_roles=('retained','acquired'))
        scope=ProductScope(product_id,'fixed_scope',(),'controlled-selection',ScopeRef('source',SOURCE))
        requirements=contract.requirements(scope,box.snapshot.identity)
        keys={rule.role:rule.key for rule in requirements.member_rules}
        with box.invoke('scenario.series.refresh',target=SOURCE,inputs={'issue':DAY},
                parameters={'as_of':DAY}) as first:
            assert first.outcome=='succeeded',first.diagnostics
            content=first.accepted_use('dataset')
            with box.invoke('operation.product.member',target=ProductTarget(PRODUCT),inputs={
                    'dataset':box.evidence.bind(content),'key':keys['retained'],'profile':profile,
                    'destination':'retained-members'},parameters={'format':profile.format}) as formed:
                assert formed.outcome=='succeeded',formed.diagnostics
                retained=formed.output('member')
        before=sum(http.calls.values())
        assert before==2
        original_effect=box.session.lookup_effect(retained.artifact.retention_effect_id)
        request=InvocationRequest('scenario.series.refresh',target=SOURCE,
            inputs={'issue':DAY},parameters={'as_of':DAY})
        empty=box.products.current(scope.slot)
        with box.invoke('cascade.analysis.release',inputs={
                'requirements':requirements,'members':(retained,),
                'member_requests':({'key':keys['acquired'],'request':request,'profile_id':profile.profile_id,
                    'product_target':ProductTarget(PRODUCT),'destination':'retained-members'},),
                'expected_token':empty,'transition_id':'mixed-explicit-publication',
                'reason':'Publish the complete independently required mixed selection.',
                'evaluated_at':datetime.now(timezone.utc)}) as result:
            assert result.outcome=='succeeded',result.diagnostics
            edition=result.output('edition')
            members={member.key:member for member in edition.manifest.members}
            assert members[keys['retained']]==retained
            assert members[keys['acquired']].content!=retained.content
            assert edition.manifest.coverage.status=='complete'
            assert edition.manifest.coverage.counts.required==edition.manifest.coverage.counts.satisfied==2
            assert edition.qualification.outcome=='pass'
            publication=result.output('publication')
            assert publication.current.current==result.accepted_use('edition')
            assert box.products.current(scope.slot)==publication.current
            started=Counter(fact.command_id for fact in box.session.journal.read(run_id=result.run_id)
                if fact.kind=='work.started')
            assert started['command.product.bind']==1
            assert started['command.product.render']==1
            assert started['command.artifact.commit']==1
            assert sum(http.calls.values())-before==2
            assert box.session.lookup_effect(retained.artifact.retention_effect_id)==original_effect
            assert len(box.products.history(slot=scope.slot).records)==1

"""Managed membership checks the exact digest, accepted output and producer."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import DomainCatalog
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from product_lifecycle_helpers import build_product


@pytest.mark.parametrize('boundary', ('value-digest', 'output-port', 'accepted-producer'))
def test_managed_qualification_refuses_wrong_exact_member_authority(tmp_path, boundary):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_product(box)
        requirements, member = product.requirements, product.member
        if boundary == 'value-digest':
            member = replace(member, content=replace(member.content, value_identity='f' * 64))
        elif boundary == 'output-port':
            record = box.session.evidence.accepted_record(member.representation)
            assert record['output_name'] == 'product'
            member = replace(member, content=member.representation)
        else:
            contract = requirements.adhoc_contract
            rule = replace(contract.member_rules[0], producer_ids=('command.observations.validate',))
            requirements = replace(contract, member_rules=(rule,)).requirements(product.scope, box.snapshot.identity)
            with box.invoke('command.observations.select', inputs={
                    'dataset': box.evidence.bind(product.content), 'query': {'metrics': ('balance',)}}) as selected:
                assert selected.outcome == 'succeeded', selected.diagnostics
                reference = selected.accepted_use('dataset')
                assert reference != product.content
            with box.invoke('operation.product.member', inputs={
                    'dataset': box.evidence.bind(reference), 'profile': product.profile,
                    'key': requirements.member_rules[0].key, 'destination': 'objects'}) as formed:
                assert formed.outcome == 'succeeded', formed.diagnostics
                member = formed.output('member')
            assert box.session.evidence.accepted_record(member.content)['producer_action_id'] == 'command.observations.select'
        before = len(box.products.editions().records), box.products.current(product.scope.slot)
        with box.invoke('command.release.assemble', inputs={
                'requirements': requirements, 'members': (member,)}) as assembled:
            if boundary == 'value-digest':
                assert assembled.outcome == 'failed', assembled.diagnostics
                assert 'evidence.accepted_use_missing' in assembled.diagnostic_codes
            else:
                assert assembled.outcome == 'succeeded', assembled.diagnostics
                assert assembled.output('candidate').coverage.status == 'complete'
                with box.invoke('command.product.qualify', inputs={
                        'candidate': box.evidence.bind(assembled.accepted_use('candidate'))}) as qualified:
                    assert qualified.outcome == 'succeeded', qualified.diagnostics
                    assessment = qualified.output('assessment')
                    assert assessment.outcome == 'fail'
                    assert any(finding.code == 'product.member_unqualified' for finding in assessment.findings)
                    with box.invoke('command.product.seal', inputs={
                            'candidate': box.evidence.bind(assembled.accepted_use('candidate')),
                            'assessment': box.evidence.bind(qualified.accepted_use('assessment'))}) as sealed:
                        assert sealed.outcome == 'failed' and 'edition' not in sealed.outputs
        assert (len(box.products.editions().records), box.products.current(product.scope.slot)) == before
        assert box.products.value(product.reference) == product.edition

"""Canonical publication reads an admitted body without widening public queries."""
from dataclasses import replace
from datetime import datetime, timezone

import pytest

from product_lifecycle_helpers import table_requirements
from stratbox.sdk.profile import LocalProfile
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.product_lifecycle import ProductPublicationIntent


MIB = 1024**2


def large_product(box):
    requirements, profile = table_requirements(box)
    # Finite authored metadata creates a genuine >4 MiB edition while keeping
    # one real retained member and all ordinary qualification checks. This
    # controlled table asserts no positive economic scientific qualification.
    notes = tuple(f'Contract note {index:04}: '+('x'*3970) for index in range(560))
    profile = replace(profile, limitations=notes)
    contract = replace(requirements.adhoc_contract, profiles=(profile,),
        limits=replace(requirements.limits, max_proof_bytes=64*MIB))
    requirements = contract.requirements(requirements.scope, box.snapshot.identity)
    dataset = SourceDataset('fixture', ({'period': '2026-11', 'metric': 'balance', 'value': 12},),
        assessment=Assessment('complete'))
    with box.invoke('command.observations.validate', inputs={'dataset': dataset}) as accepted:
        assert accepted.outcome == 'succeeded', accepted.diagnostics
        content = accepted.accepted_use('dataset')
    with box.invoke('operation.product.member', inputs={
            'dataset': box.evidence.bind(content), 'key': requirements.member_rules[0].key,
            'profile': profile, 'destination': 'objects'}) as formed:
        assert formed.outcome == 'succeeded', formed.diagnostics
        member = formed.output('member')
    with box.invoke('operation.product.build', inputs={
            'requirements': requirements, 'members': (member,)}) as built:
        assert built.outcome == 'succeeded', built.diagnostics
        edition, reference = built.output('edition'), built.accepted_use('edition')
    assert edition.qualification.complete and edition.qualification.outcome == 'pass'
    return requirements, member, edition, reference


def test_large_admitted_edition_publishes_with_finite_internal_and_public_read_budgets(
        tmp_path, monkeypatch):
    with LocalProfile(tmp_path/'profile', artifact_root=tmp_path/'files') as local:
        box, journal = local.box, local.box.session.store
        requirements, member, edition, reference = large_product(box)
        logical_bytes = journal.evidence.value_size(reference, max_bytes=64*MIB)
        assert 4*MIB < logical_bytes < requirements.limits.max_bytes
        empty = box.products.current(requirements.slot)
        intent = ProductPublicationIntent('large-body', 'publish', requirements.slot, empty,
            reference, 'Publish an independently qualified finite table.', datetime.now(timezone.utc))

        # Existing public point/body queries keep their independently chosen
        # defaults and refuse before returning a truncated or substituted value.
        with pytest.raises(ValueError, match='evidence.page_limit'):
            box.products.value(reference)
        with pytest.raises(ValueError, match='evidence.page_limit'):
            box.products.manifest(reference, limit=1, max_bytes=65536)
        with pytest.raises(ValueError, match='evidence.page_limit'):
            box.products.value(reference, max_bytes=logical_bytes-1)
        assert journal.usage()['product_transitions'] == 0

        # A stricter actual canonical owner limit still refuses publication;
        # no handler allowance can turn an unverified candidate into a commit.
        with monkeypatch.context() as limited:
            limited.setattr(journal._backend, 'max_value_bytes', 4*MIB)
            with box.invoke('command.release.publish', inputs={'intent': intent}) as refused:
                assert refused.outcome == 'failed' and not refused.outputs, refused.diagnostics
                assert any(item.code in {'evidence.object_limit', 'evidence.page_limit'}
                    for item in refused.diagnostics), refused.diagnostics
        assert box.products.current(requirements.slot) == empty
        assert journal.usage()['product_transitions'] == 0
        assert journal.products.resolve_product_transition(intent) is None

        # The real representation-availability check remains mandatory after
        # accepting a large edition and before creating a publication effect.
        artifact = tmp_path/'files'/member.artifact.reference.location
        retained = artifact.read_bytes()
        artifact.unlink()
        try:
            with box.invoke('command.release.publish', inputs={'intent': intent}) as unavailable:
                assert unavailable.outcome == 'failed' and not unavailable.outputs, unavailable.diagnostics
                assert any(item.code == 'product.edition_unqualified'
                    for item in unavailable.diagnostics), unavailable.diagnostics
        finally:
            artifact.write_bytes(retained)
        assert box.products.current(requirements.slot) == empty
        assert journal.usage()['product_transitions'] == 0

        provider = box.session.resolve_provider('products')
        read = type(provider).product_edition
        allowances = []
        def observed(self, ref, **budget):
            if self is provider:
                allowances.append(budget.get('max_bytes'))
            return read(self, ref, **budget)
        with monkeypatch.context() as counted:
            counted.setattr(type(provider), 'product_edition', observed)
            with box.invoke('command.release.publish', inputs={'intent': intent}) as published:
                assert published.outcome == 'succeeded', published.diagnostics
                receipt = published.output('publication')
        assert allowances == [64*MIB]
        assert receipt.current.current == reference
        assert box.products.current(requirements.slot) == receipt.current
        assert journal.usage()['product_transitions'] == 1
        assert box.products.value(reference, max_bytes=requirements.limits.max_bytes) == edition
        view = box.products.manifest(reference, limit=1, max_bytes=65536,
            max_read_bytes=requirements.limits.max_bytes)
        assert view['view_pages']['members']['total'] == len(view['members']) == 1

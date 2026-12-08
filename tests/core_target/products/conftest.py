"""Canonical acceptance fixtures with an explicitly empty, finite product scope.

These fixtures exercise the ledger directly, including real payload storage and
the production qualification checks. End-to-end material and Action routes use
separate integration fixtures.
"""
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from stratbox.core.publication.qualification import evaluate_candidate
from stratbox.core.storage.evidence.products import edition_selectors
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import evaluate_coverage
from stratbox.shared.data.processing.basis import BasisKey, BasisUse, BasisManifest
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductScope, ProductPublicationPolicy, ProductCandidate,
    ProductManifest, ProductEdition, ProductPublicationIntent,
)
from stratbox.shared.data.qualifications import ScopeRef
from stratbox.shared.data.state_evidence import AcceptedUseRef

NOW=datetime(2026,12,2,tzinfo=timezone.utc)


def accepted_value(journal,name,value,producer,*,output='value',dependencies=(),basis=None):
    payload=journal.acceptance.prepare_value(value,lease_id='fixture:'+name)
    record=dict(accepted_value_id=name,value_identity=fingerprint(value),output_name=output,
        value_kind=type(value).__module__+':'+type(value).__qualname__,
        value_payload_ref=payload,payload_status='retained',producer_action_id=producer,producer_authority='computation',
        dependency_uses=dependencies,basis_manifest=basis,basis_complete=True)
    if isinstance(value,ProductEdition):
        record['product_edition']=edition_selectors(value)
    try:
        journal.acceptance.commit_acceptance(commit_id=name,run_id='fixture',command_id=producer,records=(record,))
    finally:
        journal.acceptance.release_prepared('fixture:'+name)
    return AcceptedUseRef(journal.journal.stream_id,name,fingerprint(value))


def make_edition(journal,name,*,product_id='adhoc:storage.fixture',edition_value=None):
    if edition_value is None:
        policy=ProductPublicationPolicy(allow_empty=True,require_current=False,require_available=False)
        contract=ProductContract(product_id,'1','fixed_scope',(),(),policy)
        scope=ProductScope(product_id,'fixed_scope',(),'fixed',ScopeRef('product',product_id))
        requirements=contract.requirements(scope,'fixture.snapshot')
        basis=BasisManifest((BasisUse('selection',BasisKey('selection',product_id),
            requirements.expectation.identity,'composition',scope.coverage_scope),),'fixture.build')
        coverage=evaluate_coverage(requirements.expectation,(),phase='composed',observation_closed=True)
        manifest=ProductManifest(requirements.definition,scope,requirements,(),basis,coverage)
        candidate=ProductCandidate(manifest)
        candidate_ref=accepted_value(journal,name+':candidate',candidate,'command.release.assemble',
            output='candidate',basis=basis)
        assessment=evaluate_candidate(journal.evidence,candidate,candidate_ref)
        assert assessment.eligible
        assessment_ref=accepted_value(journal,name+':assessment',assessment,'command.product.qualify',
            output='assessment',dependencies=(candidate_ref,),basis=basis)
        edition_value=ProductEdition(manifest,candidate_ref,assessment_ref,assessment,NOW)
    reference=accepted_value(journal,name,edition_value,'command.product.seal',output='edition',
        dependencies=(edition_value.candidate,edition_value.assessment),basis=edition_value.manifest.basis)
    return SimpleNamespace(reference=reference,value=edition_value,slot=edition_value.slot)


def transition(journal,edition,identity,operation='publish',*,expected=None,predecessor=None):
    expected=expected or journal.products.product_token(edition.slot)
    if operation=='replace' and predecessor is None:
        predecessor=expected.current
    return ProductPublicationIntent(identity,operation,edition.slot,expected,
        edition.reference,'fixture reason',NOW,predecessor)


@pytest.fixture
def product_fixture():
    return SimpleNamespace(edition=make_edition,accept=accepted_value,transition=transition,now=NOW)

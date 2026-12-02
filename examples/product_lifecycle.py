"""Build, publish and deliver a finite local product using ordinary Actions.

Run with an explicit workspace:
    python examples/product_lifecycle.py --workspace ./product-workspace

Add --change-profile to reuse the exact accepted content, form a JSON
representation and build another edition through the common processing planner.

The two rows are authored demonstration data. Their complete selected scope
establishes no claim about an external publication or a domain calculation.
A repeated invocation creates a new edition, conditionally replaces the exact
observed current edition and writes into a new delivery directory.
"""
from __future__ import annotations

from argparse import ArgumentParser
from dataclasses import replace
from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
from uuid import uuid4

from stratbox.core.materials.references import provider_scope
from stratbox.sdk.profile import LocalProfile
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.product_lifecycle import (
    DeliveryIntent, DeliveryMember, ProductAvailabilityRequest, ProductContract,
    ProductMemberRule, ProductProcessingGoal, ProductPublicationPolicy, ProductScope, RepresentationProfile,
)
from stratbox.shared.data.qualifications import ScopeRef


def checked(result, operation):
    if result.outcome != 'succeeded':
        codes = ', '.join(item.code for item in result.diagnostics)
        raise RuntimeError(f'{operation}: {result.outcome}: {codes}')


def reform_json(box, requirements, representation, member, edition_ref, content_ref):
    """Change the representation while reusing the exact accepted table."""
    profile = replace(representation, format='json', media_type='application/json')
    contract = replace(requirements.adhoc_contract, version='2', profiles=(profile,))
    changed_requirements = contract.requirements(requirements.scope, box.snapshot.identity)
    goal = ProductProcessingGoal(changed_requirements, (member,), edition=edition_ref)
    assessment = box.products.processing(goal, evaluated_at=datetime.now(timezone.utc))
    requests = {
        0: {'steps': (
            {'entrance_input': 'dataset', 'result_port': 'view'},
            {'previous_input': 'view', 'parameters': {'format': 'json'}, 'result_port': 'product'},
            {'previous_input': 'material', 'inputs': {'destination': 'retained-json'}, 'result_port': 'reference'},
            {'inputs': {'content': box.evidence.bind(content_ref), 'key': member.key, 'profile': profile},
             'step_inputs': {'representation': 1, 'reference': 2}, 'result_port': 'member'},
        )},
        1: {'steps': (
            {'inputs': {'requirements': changed_requirements},
             'decision_inputs': {'members': (0,)}, 'result_port': 'candidate'},
            {'previous_input': 'candidate', 'result_port': 'assessment'},
            {'step_inputs': {'candidate': 0, 'assessment': 1}, 'result_port': 'edition'},
        )},
    }
    with box.run(box.prepare_processing(assessment, requests)) as result:
        checked(result, 'Reform the representation through the common planner')
        updated_member, updated_edition = result.output('results')
    if updated_member.content != content_ref:
        raise RuntimeError('Profile-only processing changed the exact accepted table.')
    if updated_member.artifact.byte_identity == member.artifact.byte_identity:
        raise RuntimeError('The CSV-to-JSON representation change preserved the old bytes.')
    return {'reused_exact_content': True, 'format': profile.format,
            'scheduled_actions': [action for decision in assessment.decisions
                                  for action in (decision.action_id, *decision.prerequisites)],
            'edition': box.describe_product(updated_edition)}


def run_demo(workspace, *, change_profile=False):
    """Return bounded descriptions after verifying the actual delivered bytes."""
    workspace = Path(workspace).resolve()
    evaluated_at = datetime.now(timezone.utc)
    request_id = 'example-' + uuid4().hex
    with LocalProfile(workspace / 'profile', artifact_root=workspace / 'files') as local:
        box, store = local.box, local.providers['filestore']
        product_id = 'adhoc:example.selected-table'
        representation = RepresentationProfile('example.table.csv', 'csv', 'text/csv',
            'stratbox.core.commands.products:product_render')
        rule = ProductMemberRule(
            MemberKey('product_content', product_id, (('role', 'table'),)),
            'table', ('data.source_dataset',), completeness='selected_scope',
            representation_profile_id=representation.profile_id,
        )
        contract = ProductContract(product_id, '1', 'fixed_scope', (rule,), (representation,),
            ProductPublicationPolicy(require_current=False,
                required_profiles=(representation.profile_id,)), required_roles=('table',))
        scope = ProductScope(product_id, 'fixed_scope', (), 'selected',
            ScopeRef('source', 'example.local'), knowledge_policy='pinned',
            evaluated_at=evaluated_at)
        # This obligation is independent of every later execution outcome.
        requirements = contract.requirements(scope, box.snapshot.identity)
        dataset = SourceDataset('example.local', (
            {'period': '2026-10', 'metric': 'balance', 'value': Decimal('12.50')},
            {'period': '2026-11', 'metric': 'balance', 'value': Decimal('13.25')},
        ), assessment=Assessment('complete'))
        with box.invoke('command.observations.validate', inputs={'dataset': dataset}) as accepted:
            checked(accepted, 'Validate selected rows')
            content = accepted.accepted_use('dataset')
        with box.invoke('operation.product.member', inputs={
                'dataset': box.evidence.bind(content),
                'key': requirements.member_rules[0].key,
                'profile': representation, 'destination': 'retained'}) as formed:
            checked(formed, 'Retain and bind the exact representation')
            member = formed.output('member')

        previous = box.products.current(scope.slot)
        with box.invoke('operation.product.build', inputs={
                'requirements': requirements, 'members': (member,)}) as built:
            checked(built, 'Assemble, qualify and seal the edition')
            edition_ref, edition = built.accepted_use('edition'), built.output('edition')
        if box.products.current(scope.slot) != previous:
            raise RuntimeError('Building an edition changed the publication token.')

        operation = 'publish' if previous.current is None else 'replace'
        transition_inputs = {
            'edition': box.evidence.bind(edition_ref), 'expected_token': previous,
            'transition_id': request_id, 'operation': operation,
            'reason': 'Publish the explicitly selected demonstration table.',
            'evaluated_at': evaluated_at,
        }
        if operation == 'replace':
            transition_inputs['predecessor'] = previous.current
        with box.invoke('command.release.prepare', inputs=transition_inputs) as prepared:
            checked(prepared, 'Prepare the exact publication transition')
            transition = prepared.output('intent')
        with box.invoke('command.release.' + operation, inputs={'intent': transition}) as published:
            checked(published, 'Commit the conditional publication transition')
            publication = published.output('publication')

        destination = f'deliveries/{request_id}/table.csv'
        marker = f'deliveries/{request_id}/complete.json'
        delivery = DeliveryIntent(
            request_id, edition_ref, requirements.expectation,
            (DeliveryMember(member.key, member.artifact, destination,
                provider_scope(store, destination)),),
            provider_scope(store, 'deliveries'), 'deliveries',
            marker_destination=marker, marker_provider_scope=provider_scope(store, marker),
            expected=publication.current, evaluated_at=evaluated_at,
            knowledge_cut=local.journal.knowledge_cut(),
        )
        plan = box.products.plan_delivery(delivery)
        if store.exists(destination):
            raise RuntimeError('Preparing the delivery unexpectedly wrote a file.')
        with box.run(plan) as delivered:
            checked(delivered, 'Deliver the exact edition')
            receipt = delivered.output('delivery')
        if receipt.outcome != 'confirmed':
            raise RuntimeError(f'The delivery remains {receipt.outcome}.')
        if store.inspect_file(destination).identity != member.artifact.byte_identity:
            raise RuntimeError('Delivered bytes differ from the accepted edition member.')
        if box.products.current(scope.slot) != publication.current:
            raise RuntimeError('Physical delivery changed canonical publication.')

        availability = box.products.availability(ProductAvailabilityRequest(
            edition_ref, datetime.now(timezone.utc)))
        result = {
            'product': product_id,
            'edition': box.describe_product(box.products.edition(edition_ref)),
            'coverage': edition.manifest.coverage.status,
            'publication': box.describe_product(publication),
            'delivery': box.describe_product(box.products.delivery(request_id)),
            'retained_availability': [item.status for item in availability],
            'files': [str(workspace / 'files' / destination), str(workspace / 'files' / marker)],
        }
        if change_profile:
            result['profile_change'] = reform_json(box, requirements, representation,
                member, edition_ref, content)
            if box.products.current(scope.slot) != publication.current:
                raise RuntimeError('Representation processing changed canonical publication.')
        return result


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--change-profile', action='store_true')
    args = parser.parse_args(argv)
    print(json.dumps(run_demo(args.workspace, change_profile=args.change_profile), indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

"""Run the authored regional scenario through the persistent analytical SDK."""

from datetime import date, datetime, timezone

from stratbox.actions.products.regional_mart.matrix import declared_expectation
from stratbox.actions.products.regional_mart.profile import BOOK_NAMES, INDEX_NAME, PRODUCT_ID, PROFILE_ID
from stratbox.actions.scenarios.regional_mart.recipe import scope_axes
from stratbox.shared.data.product_lifecycle import ProductScope
from stratbox.shared.data.qualifications import ScopeRef
from stratbox.sdk.machine_evidence import fulfillment_page_view


def _date(value):
    if type(value) is date:
        return value
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError('Dates must use YYYY-MM-DD.')
    return result


def run(context, *, data_root, date_from, date_to, snapshot_id=None,
        profile_id=PROFILE_ID, geography=('iso3166-1-alpha2:RU',), allow_partial=False):
    """Build and deliver the exact three workbooks plus their verification index."""
    lower, upper = _date(date_from), _date(date_to)
    geography = tuple(geography)
    context.allow_partial = allow_partial
    scope = ProductScope(PRODUCT_ID, 'fixed_scope', scope_axes(profile_id, lower, upper, geography),
        'regional-mart', ScopeRef('product', PRODUCT_ID), knowledge_policy='pinned',
        variant_id='pilot-partial' if allow_partial else 'pilot-complete')
    requirements = context.box.products.requirements(scope)
    arguments = {'data_root': context.relative(data_root), 'profile_id': profile_id,
        'date_from': lower, 'date_to': upper, 'geography': geography, 'allow_partial': allow_partial,
        'requirements': requirements, 'expectation': declared_expectation(lower, upper, geography)}
    if snapshot_id is not None:
        arguments['snapshot_id'] = snapshot_id
    for role, name in BOOK_NAMES.items():
        context.require_product(role, name, role='workbook')
    context.require_product('index', INDEX_NAME, role='metadata')
    with context.phase('calculation'), context.invoke('scenario.regional_mart.build', inputs=arguments) as result:
        if 'assessment' in result.accepted_uses:
            assessment = result.output('assessment')
            executed = set(assessment.observed)
            context.expect('regional_observations', assessment.expected,
                           source=assessment.coverage.expectation_identity,
                           closed=assessment.status != 'unknown', phase='accepted',
                           basis_identity=assessment.coverage.basis_identity)
            for key in assessment.expected:
                context.record(key, group='regional_observations',
                               status='processed' if key in executed else 'missing')
            page = result.fulfillment()
            if page.records:
                context.confirm_coverage(result.run_id, fulfillment_page_view(page), bindings={
                    'regional_observations': ('root', 'regional-observations', 'accepted')})
        result.require()
        matrix = result.output('dataset')
        edition = result.output('edition')
        edition_ref = result.accepted_use('edition')
        token = _publish(context, edition, edition_ref)
        receipt = context.deliver_edition(edition, edition_ref,
            {**{role: (name, 'workbook') for role, name in BOOK_NAMES.items()},
             'index': (INDEX_NAME, 'metadata')}, marker='complete.json', publication=token)
        return {'profile_id': profile_id, 'snapshot_id': matrix.semantics['snapshot_id'],
                'matrix_identity': matrix.identity, 'edition_identity': edition.identity,
                'coverage': matrix.assessment.status, 'delivery_id': receipt.delivery_id}


def _publish(context, edition, edition_ref):
    previous = context.box.products.current(edition.slot)
    operation = 'publish' if previous.current is None else 'replace'
    arguments = {'edition': context.box.evidence.bind(edition_ref), 'expected_token': previous,
        'transition_id': context.output_dir.name, 'operation': operation,
        'reason': 'Publish the verified regional workbook edition.', 'evaluated_at': datetime.now(timezone.utc)}
    if previous.current is not None:
        arguments['predecessor'] = previous.current
    with context.invoke('command.release.prepare', inputs=arguments) as prepared:
        intent = prepared.require().output('intent')
    with context.invoke(f'command.release.{operation}', inputs={'intent': intent}) as published:
        return published.require().output('publication').current

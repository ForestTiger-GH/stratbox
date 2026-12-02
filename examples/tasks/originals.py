"""Finite multi-source original collection with explicit partial outcomes."""
from __future__ import annotations

from dataclasses import dataclass
import re

from stratbox.actions.model.targets import FeedTarget, SeriesTarget
from stratbox.shared.data.expectations import ExpectationSet, MemberKey
from stratbox.shared.data.selection import IssueQuery


@dataclass(frozen=True)
class OriginalSourceRequest:
    source_id: str
    query: object = None
    expected_assets: tuple[tuple[str, str], ...] = ()


def _token(value):
    return re.sub(r'[^A-Za-z0-9_.-]', '_', value)


def _checked(result, action):
    if result.outcome != 'succeeded':
        codes = tuple(item.code for item in result.diagnostics)
        raise RuntimeError(f'{action}: {result.outcome}: {codes}')
    return result


def _expected(scope, names):
    return ExpectationSet(scope, 'explicit-request:' + scope, required=tuple(
        MemberKey('archive_member', scope, (('name', name),)) for name in names), closed=True)


def archive_original_sources(box, requests, *, destination='archives',
        named_destination=None, expected_destination=None, continue_on_error=False,
        supplied_originals=None, source_inputs=None):
    """Archive requested source branches and return every original obligation.

    Fixed URLs have one explicit ``original`` member. Indexed sources/feeds
    require independent exact ``(issue_id, asset_id)`` membership; this task
    never derives its requested inventory from whichever downloads succeed.
    ``supplied_originals`` can provide a late exact original for a fixed source.
    The outer archive records source outcomes separately from physical ZIP
    membership. Confirmed successes remain retained when a branch fails.
    """
    requests = tuple(OriginalSourceRequest(value) if isinstance(value, str) else value for value in requests)
    if (not requests or len(requests) > 100 or any(not isinstance(value, OriginalSourceRequest) for value in requests)
            or len({value.source_id for value in requests}) != len(requests)):
        raise ValueError('Choose between one and 100 distinct source requests.')
    supplied_originals, source_inputs = dict(supplied_originals or {}), dict(source_inputs or {})
    outer, outcomes = [], []
    expected_outer = tuple(f'{number:03d}-{_token(item.source_id)}.zip'
        for number, item in enumerate(requests, 1))
    for ordinal, request in enumerate(requests):
        source_id = request.source_id
        preserved, failures, members = [], [], []
        selection_evidence = None
        descriptor = box.sources.descriptor(source_id)
        target = FeedTarget(source_id) if descriptor.target_kind == 'feed' else SeriesTarget(source_id)
        direct = descriptor.delivery_mode == 'fixed_url'
        if not direct and not request.expected_assets:
            raise ValueError('Indexed original tasks require independently selected exact issue/asset membership.')
        names = ('original',) if direct else tuple(
            _token(issue) + '__' + _token(asset) for issue, asset in request.expected_assets)
        if len(set(names)) != len(names):
            raise ValueError('Expected source members must have unique safe archive names.')
        try:
            if source_id in supplied_originals:
                if not direct:
                    raise ValueError('Use explicit per-asset selections for an indexed late entrance.')
                material = supplied_originals[source_id]
                with box.invoke('operation.source.check', target=target,
                        inputs={'material': material}) as checked:
                    _checked(checked, 'operation.source.check')
                    identified = checked.output('material')
                    with box.invoke('command.artifact.commit', inputs={
                            'material': identified,
                            'destination': destination + '/originals'}) as saved:
                        _checked(saved, 'command.artifact.commit')
                        members.append({'name': 'original', 'material': saved.output('reference')})
                    preserved.append({'name': 'original', 'sha256': identified.identity.sha256,
                        'entrance': 'identified_supplied_original'})
            else:
                query = request.query
                if query is None and not direct:
                    query = IssueQuery(mode='exact', issues=tuple(dict.fromkeys(
                        issue for issue, _ in request.expected_assets)),
                        asset_ids=tuple(dict.fromkeys(asset for _, asset in request.expected_assets)))
                check_inputs = {**source_inputs.get(source_id, {})}
                if query is not None:
                    check_inputs['query'] = query
                with box.invoke('operation.source.check', target=target, inputs=check_inputs) as checked:
                    _checked(checked, 'operation.source.check')
                    if direct and not {'index', 'listing', 'location'} & check_inputs.keys():
                        material = checked.output('material')
                        with box.invoke('command.artifact.commit', inputs={
                                'material': material,
                                'destination': destination + '/originals'}) as saved:
                            _checked(saved, 'command.artifact.commit')
                            reference = saved.output('reference')
                        members.append({'name': 'original', 'material': reference})
                        preserved.append({'name': 'original', 'sha256': material.identity.sha256,
                            'entrance': 'observed_fixed_url'})
                        assets = ()
                    else:
                        selection = checked.output('selection')
                        report = checked.output('report')
                        selection_evidence = {'basis_identity': report.basis_identity,
                            'missing': tuple(report.missing), 'not_observed': tuple(report.not_observed),
                            'ambiguous': tuple(report.ambiguous), 'reasons': tuple(report.reasons)}
                        actual = {(asset.issue_id, asset.asset_id): asset for asset in selection.entries}
                        missing = set(request.expected_assets) - actual.keys()
                        failures.extend({'issue_id': issue, 'asset_id': asset,
                            'reason': 'selection_unresolved' if report.ambiguous else 'not_observed'}
                            for issue, asset in sorted(missing))
                        assets = tuple((name, actual[key]) for name, key in zip(names, request.expected_assets)
                            if key in actual)
                for name, asset in assets:
                    with box.invoke('operation.material.receive', target=target,
                            inputs={'locator': asset, 'destination': destination + '/originals'}) as received:
                        if received.outcome != 'succeeded':
                            failures.append({'issue_id': asset.issue_id, 'asset_id': asset.asset_id,
                                'reason': received.outcome,
                                'diagnostics': tuple(item.code for item in received.diagnostics)})
                            if not continue_on_error:
                                _checked(received, 'operation.material.receive')
                            continue
                        material = received.output('material')
                        members.append({'name': name, 'material': received.output('reference')})
                        preserved.append({'name': name, 'sha256': material.identity.sha256,
                            'issue_id': asset.issue_id, 'asset_id': asset.asset_id})
            if failures and not continue_on_error:
                raise RuntimeError('The selected source membership is incomplete.')
            if members:
                with box.invoke('scenario.archive.originals', inputs={'members': tuple(members),
                        'expected': _expected('source-originals:' + source_id, names),
                        'destination': destination}) as retained:
                    _checked(retained, 'scenario.archive.originals')
                    outer.append({'name': expected_outer[ordinal], 'material': retained.output('reference')})
                    status = 'succeeded' if retained.output('assessment').complete and not failures else 'partial'
                    outcomes.append({'source_id': source_id, 'outcome': status,
                        'preserved': tuple(preserved), 'failures': tuple(failures),
                        'selection_evidence': selection_evidence,
                        'archive_sha256': retained.output('reference').identity.sha256,
                        'effect_id': retained.output('receipt').effect_id})
            else:
                outcomes.append({'source_id': source_id, 'outcome': 'failed',
                    'preserved': (), 'failures': tuple(failures), 'selection_evidence': selection_evidence})
        except (RuntimeError, ValueError, TypeError, OSError) as error:
            if not continue_on_error:
                raise
            outcomes.append({'source_id': source_id, 'outcome': 'failed',
                'preserved': tuple(preserved), 'failures': (*failures,
                    {'reason': type(error).__name__, 'detail': str(error)[:2000]}),
                'selection_evidence': selection_evidence})
    report = {'sources': tuple(outcomes), 'required_source_count': len(requests),
        'successful_source_count': sum(item['outcome'] == 'succeeded' for item in outcomes),
        'goal_status': 'complete' if all(item['outcome'] == 'succeeded' for item in outcomes) else 'partial'}
    with box.invoke('command.value.encode', inputs={'value': report}) as encoded:
        _checked(encoded, 'command.value.encode')
        outer.append({'name': 'manifest.json', 'material': encoded.output('representation')})
        inputs = {'members': tuple(outer), 'expected': _expected('multi-source-originals',
            (*expected_outer, 'manifest.json')), 'destination': destination}
        parameters = {}
        if named_destination is not None:
            inputs['named_destination'] = named_destination
        if expected_destination is not None:
            inputs['expected_destination'] = expected_destination
            parameters['policy'] = 'replace_if_matches'
        with box.invoke('scenario.archive.originals', inputs=inputs, parameters=parameters) as archived:
            _checked(archived, 'scenario.archive.originals')
            return {**report, 'reference': archived.output('reference'),
                'assessment': archived.output('assessment'), 'receipt': archived.output('receipt'),
                'manifest': archived.output('manifest'),
                'delivery_receipt': archived.outputs.get('delivery_receipt')}

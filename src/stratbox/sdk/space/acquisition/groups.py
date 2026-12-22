"""Bind a statistical profile to a registered local route, independent of source availability."""
from stratbox.core.storage.space.record_groups import RecordCommit
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.sdk.space.intake.recognition import issue_key, partition
from stratbox.sdk.space.layout.naming import record_names
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import Material


def _profile(space, target, profile):
    from stratbox.shared.data.space.statistical_csv import supports_profile
    statistics = space._catalog.statistics
    if isinstance(profile, str):
        profile = statistics.record_profiles[profile]
    if not supports_profile(profile) or statistics.record_profiles.get(profile.id, profile) != profile:
        raise ValueError('records.profile_mismatch')
    allowed = space._catalog.domains.get(target).record_profile_ids
    if (allowed or profile.id in statistics.record_profiles) and profile.id not in allowed:
        raise ValueError('records.undeclared_profile')
    return profile


def retain(space, *, profile, selection, dataset, group, asset_id, expected_generation, purpose):
    if (dataset is None) == (group is None):
        raise ValueError('records.one_entrance_required')
    if dataset is not None:
        target, issue, table, identity = dataset.series, dataset.issue, dataset.table, dataset.identity
        entrance = {'dataset': dataset}
    else:
        meta = group['descriptor']
        target, issue, table, identity = (meta[k] for k in ('target', 'issue', 'table', 'source_identity'))
        entrance = {'group': group}
    route = space.routes.resolve(target, asset_id)
    profile = _profile(space, target, profile)
    if issue_key(issue) != issue or not selection:
        raise ValueError('records.selection_mismatch')
    scope = fingerprint((target, route.asset_id, issue, table, profile.identity, selection))
    prefix = '/'.join((route.prefix, partition(route, issue), route.slot, 'profiles', scope))
    member = 'table/part-0001.csv'
    filename = record_names(space.routes, route, issue, (member,), 'table',
                            profile=profile.id, selection=scope)[member]
    provider = RecordCommit(space.store, prefix, filename, asset=route.asset_id, target=target, issue=issue,
                            table=table, profile=profile, selection=selection, source_identity=identity,
                            expected_generation=expected_generation)
    from stratbox.sdk.space.session import current_run
    run = current_run(space)
    open_box = run.open_box if run is not None else space._new_box
    with open_box(extra_providers={'record_store': provider}) as box:
        result = invoke(box, 'operation.records.retain', dict(entrance, request=provider.request,
                        profile=profile, selection=selection, purpose=purpose))
    evidence = provider.reconcile(provider.request)
    if evidence is None or evidence['group'] != result['group']['identity'] or (
            tuple(evidence['references']) != tuple(result['references'])):
        raise ValueError('records.postcondition_failed')
    return dict(result, references=tuple(space.store.member(key) for key in result['references']))


def qualify(space, reference, profile, selection, purpose):
    """Check receipt, scope and declared controls before loading table bytes."""
    from stratbox.shared.data.space.statistical_csv import coverage_proof
    if reference.role != 'records' or not space.store.check_members((reference,)):
        raise ValueError('records.pin_mismatch')
    metadata = reference.metadata
    profile = _profile(space, metadata['target'], profile)
    descriptor = metadata.get('descriptor')
    if not descriptor or not descriptor.get('basis'):
        raise ValueError('records.basis_required')
    if (descriptor['sha256'] != reference.sha256 or metadata['table_sha256'] != reference.sha256
            or fingerprint(descriptor) != metadata['group_identity']
            or descriptor['profile_identity'] != profile.identity
            or descriptor['selection_id'] != selection
            or any(metadata[k] != descriptor[k] for k in ('issue', 'target', 'schema', 'profile_id', 'selection_id'))):
        raise ValueError('records.profile_mismatch')
    coverage = coverage_proof(descriptor)
    if purpose not in coverage.eligible_uses or purpose not in profile.eligible_uses:
        raise ValueError('records.ineligible_use')
    if any(item.startswith('control:') and item[8:] not in coverage.controls
           for item in profile.evidence_requirements):
        raise ValueError('records.missing_control')
    return profile, coverage


def reopen(space, reference, profile, selection, purpose):
    profile, _ = qualify(space, reference, profile, selection, purpose)
    metadata = reference.metadata
    descriptor = metadata['descriptor']
    material = Material(space.store.read(reference), 'text/csv', metadata['target'], charset='utf-8',
                        metadata={k: metadata[k] for k in ('issue', 'schema', 'profile_id', 'selection_id')})
    with space.box() as box:
        return invoke(box, 'operation.records.open', dict(material=material, claim=descriptor, profile=profile,
                                                          selection=selection, purpose=purpose))

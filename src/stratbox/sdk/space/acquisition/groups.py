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
    edition = dataset.edition if dataset is not None else group['descriptor']['edition']
    owner = None
    if getattr(space._catalog.domains.get(target), 'statistical_service', None):
        from stratbox.actions.preparation.selection import service
        owner = service(space._catalog, target)
    if hasattr(owner, 'filename'):
        from stratbox.shared.data.space.statistical_csv import verify_group
        value = dataset if dataset is not None else verify_group(group, profile, selection, purpose=purpose)['dataset']
        owner.verify(value)
        # Revisions have independent immutable slots. Within one edition the
        # optimistic generation and no-regression checks remain unchanged.
        scope = fingerprint((scope, edition))
    prefix = '/'.join((route.prefix, partition(route, issue), route.slot, 'profiles', scope))
    member = 'table/part-0001.csv'
    filename = (owner.filename(target, issue, table, selection, edition) if hasattr(owner, 'filename')
                else record_names(space.routes, route, issue, (member,), 'table',
                                  profile=profile.id, selection=scope)[member])
    provider = RecordCommit(space.store, prefix, filename, asset=route.asset_id, target=target, issue=issue,
                            table=table, profile=profile, selection=selection, source_identity=identity,
                            expected_generation=expected_generation, observe_availability=hasattr(owner, 'filename'))
    from stratbox.sdk.space.session import current_run
    run = current_run(space)
    open_box = run.open_box if run is not None else space._new_box
    with open_box(extra_providers={'record_store': provider}) as box:
        result = invoke(box, 'operation.records.retain', dict(entrance, request=provider.request,
                        profile=profile, selection=selection, purpose=purpose),
                        target=target if profile.id in space._catalog.statistics.record_profiles else None)
    evidence = provider.reconcile(provider.request)
    if evidence is None or evidence['group'] != result['group']['identity'] or (
            tuple(evidence['references']) != tuple(result['references'])):
        raise ValueError('records.postcondition_failed')
    return dict(result, references=tuple(space.store.member(key) for key in result['references']))


def _descriptor(space, reference):
    """Only registered single-member statistical groups can use this inverse."""
    if reference.role != 'records' or not space.store.check_members((reference,)):
        raise ValueError('records.pin_mismatch')
    metadata = reference.metadata
    descriptor = metadata.get('descriptor')
    if not descriptor:
        raise ValueError('records.basis_required')
    if (descriptor['sha256'] != reference.sha256 or metadata['table_sha256'] != reference.sha256
            or fingerprint(descriptor) != metadata['group_identity']
            or any(metadata[k] != descriptor[k] for k in ('issue', 'target', 'schema', 'profile_id', 'selection_id'))):
        raise ValueError('records.pin_mismatch')
    return descriptor


def qualify(space, reference, profile, selection, purpose):
    """Check receipt, scope and declared controls before loading table bytes."""
    from stratbox.shared.data.space.statistical_csv import coverage_proof
    descriptor = _descriptor(space, reference)
    profile = _profile(space, descriptor['target'], profile)
    if not descriptor.get('basis'):
        raise ValueError('records.basis_required')
    if descriptor['profile_identity'] != profile.identity or descriptor['selection_id'] != selection:
        raise ValueError('records.profile_mismatch')
    coverage = coverage_proof(descriptor)
    if purpose not in coverage.eligible_uses or purpose not in profile.eligible_uses:
        raise ValueError('records.ineligible_use')
    if any(item.startswith('control:') and item[8:] not in coverage.controls
           for item in profile.evidence_requirements):
        raise ValueError('records.missing_control')
    return profile, coverage


def reopen(space, reference, profile, selection, purpose):
    if (profile is None) != (selection is None) or profile is None and purpose != 'source':
        raise ValueError('records.selection_mismatch')
    metadata = reference.metadata
    if profile is None and metadata.get('schema') == 'regional.office-density.annual.v1':
        from stratbox.sdk.space.acquisition.records import read_records
        if space.store.member(reference.key) != reference:
            raise ValueError('space.density_records_required')
        return {'rows': read_records(space, reference)}
    if profile is None:
        descriptor = _descriptor(space, reference)
        options = {}
    else:
        profile, _ = qualify(space, reference, profile, selection, purpose)
        descriptor = metadata['descriptor']
        options = dict(profile=profile, selection=selection, purpose=purpose)
    material = Material(space.store.read(reference), 'text/csv', metadata['target'], charset='utf-8',
                        metadata={k: metadata[k] for k in ('issue', 'schema', 'profile_id', 'selection_id')})
    with space.box() as box:
        registered = profile is not None and profile.id in space._catalog.statistics.record_profiles
        result = invoke(box, 'operation.records.open', dict(options, material=material, claim=descriptor),
                      target=descriptor['target'] if registered else None)
    if registered and getattr(space._catalog.domains.get(descriptor['target']), 'statistical_service', None):
        from stratbox.actions.preparation.selection import service
        owner = service(space._catalog, descriptor['target'])
        if hasattr(owner, 'project_table'):
            owner.verify(result['dataset'])
    return result

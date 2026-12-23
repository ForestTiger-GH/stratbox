"""Translate a ready pure-plan node to a Core call or a writer-owned admission."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace

from stratbox.actions.preparation.goals import Members, Ref
from stratbox.actions.preparation.selection import property_parameters, service
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.selection import IssueQuery

from ..acquisition.sources import accepted_original, asset_filename, open_original, retain_source, utc_instant
from ..planning.named import _eligible_at


@dataclass(frozen=True)
class Call:
    target: str | None
    inputs: Mapping
    parameters: Mapping


def _selection(selection, demand, cut):
    entry, = selection.entries
    if (entry.source_id != demand.series or (entry.issue_id or 'rolling') != demand.issue
            or not _eligible_at(entry.metadata, cut)):
        raise ValueError('goals.asset_mismatch')
    return entry


def _body(ctx, goal, route, parent):
    d = route.demand
    inputs = goal.inputs
    slot = ctx.space.routes.resolve(goal.target, purpose='originals')
    if route.entrance.case == 'originals':
        item = open_original(ctx.space, goal.target, None if d.issue == 'rolling' else d.issue,
                             reference=route.entrance.reference, sha256=d.edition or inputs.get('sha256'),
                             decode=bool(route.mask))
        if d.issue == 'rolling' and not item.issue:
            item = replace(item, issue=d.issue, material=replace(item.material,
                           metadata=dict(item.material.metadata, issue_id=d.issue)))
        return item
    material, name, fmt = inputs.get('material'), inputs.get('filename'), inputs.get('format')
    if parent:
        material, = parent['materials']
        entry = parent['asset']
        if fmt and fmt != entry.format:
            raise ValueError('goals.format_mismatch')
        fmt = entry.format
        name = d.issue + '.json' if fmt == 'json' else asset_filename(entry)
    if not name and material is not None:
        name = getattr(material, 'metadata', {}).get('filename')
        record = ctx.space._catalog.domains.get(d.series, kind='series')
        if not name and record.statistical_service:
            owner = service(ctx.space._catalog, d.series)
            if hasattr(owner, 'supplied_filename'):
                name = owner.supplied_filename(d.series, d.issue)
                if not name and d.issue == 'rolling' and getattr(record.publication, 'locator', None):
                    from ..acquisition.sources import publisher_filename
                    name = publisher_filename(record.publication.locator)
    item = accepted_original(ctx.space, ctx.box, slot, d.issue, material, name, fmt, inputs.get('sha256'),
                             decode=bool(route.mask))
    if d.edition and d.edition != item.material.identity.sha256:
        raise ValueError('goals.edition_mismatch')
    if parent:
        evidence = next((fact for fact in reversed(material.lineage)
                         if isinstance(fact, FetchEvidence)), parent.get('acquisition_evidence'))
        if evidence is None or evidence.material_identity != material.identity:
            raise ValueError('goals.acquisition_receipt_required')
        receipt = dict(item.evidence, origin='network', request_identity=evidence.request_identity,
                       http_status=evidence.status_code, observed_at=utc_instant(evidence.observed_at).isoformat())
        receipt.update({key: entry.metadata[key] for key in ('index_identity', 'published_on', 'modified_on')
                        if key in entry.metadata})
        item = replace(item, evidence=receipt)
    return item


def _render(ctx, goal, d, parent):
    if d.series:
        dataset = parent['dataset']
    else:
        dataset = ctx.resolve(goal.inputs.get('columns', goal.inputs.get('dataset')))
    profile = goal.profile or ('aligned' if isinstance(dataset, tuple) else 'native')
    render = {k: v for k, v in goal.parameters.items() if k not in ('use', 'languages')}
    options = dict({'format': 'csv', 'view_profile': profile}, **render)
    return Call(d.product, {'dataset': dataset}, options)


def prepare(ctx, step):
    goal = ctx.goals[step.owner]
    route = ctx.routes[step.owner]
    d, kind = route.demand, step.kind
    parent = ctx.values[step.requires[0]] if step.requires else {}
    if kind == 'gap':
        raise ValueError('goals.' + route.rejection)
    if kind == 'call':
        return Call(goal.target, ctx.resolve(goal.inputs), goal.parameters)
    if kind == 'deliver':
        return ctx.deliver(goal)
    if kind == 'check':
        query = IssueQuery(mode='rolling' if d.issue == 'rolling' else 'exact',
                           issues=() if d.issue == 'rolling' else (d.issue,), evaluated_at=ctx.request.known_at,
                           formats=(goal.inputs['format'],) if goal.inputs.get('format') else ())
        args = {'query': query}
        if 'listing' in goal.inputs:
            args['listing'] = goal.inputs['listing']
        return Call(d.series, args, {})
    if kind == 'fetch':
        selection = goal.inputs.get('selection', parent.get('selection'))
        entry = _selection(selection, d, ctx.request.known_at)
        if parent.get('material') is not None:
            return dict(materials=(parent['material'],), asset=entry,
                        acquisition_evidence=parent.get('acquisition_evidence'))
        return Call(d.series, {'selection': selection}, {})
    if kind == 'original':
        source = _body(ctx, goal, route, parent)
        return {'source': source, 'material': source.material}
    if kind == 'save_original':
        item = parent['source']
        slot = ctx.space.routes.resolve(goal.target, purpose='originals')
        return {'group': (item.parent or retain_source(ctx.space, slot, item),)}
    if kind == 'extract':
        item = parent['source']
        payload = ({'physical': item.physical} if getattr(item, 'physical', None) is not None
                   else {'material': item.material})
        issue = {'issue_id': d.issue, 'source_name': item.filename, 'as_of': d.issue}
        if d.table:
            owner = service(ctx.space._catalog, d.series)
            options = owner.extraction_options(d.series, route.mask, issue)
            return Call(d.series, dict(payload, issue=issue), {'format': item.format, **options})
        return Call(d.series, dict(payload, issue=issue), {'format': item.format, 'fields': route.mask})
    if kind == 'records':
        ref = route.entrance.reference
        opened = ctx.space.open_records(ref, profile=ref.metadata['profile_id'],
                                        selection=ref.metadata['selection_id'])
        return {'dataset': opened['dataset']}
    if kind == 'dataset':
        return {'dataset': goal.inputs['dataset']}
    if kind == 'project':
        owner = service(ctx.space._catalog, d.series)
        source = parent['dataset']
        if d.table:
            failure = parent.get('table_failures', {}).get(d.fields[0])
            if failure:
                raise ValueError('records.table_rejected.' + failure)
            return {'dataset': owner.project_table(source, d)}
        if hasattr(owner, 'project_regions'):
            table = owner.project_regions(source, goal.select or (), profile=d.profile, regions=d.regions)
        else:
            table = owner.project(source, goal.select or (), profile=d.profile)
        if (table.series != d.series or table.issue != d.issue
                or not owner.covers(d.series, d.issue, table.coverage, d.profile, members=goal.select or ())):
            raise ValueError('goals.projection_failed')
        return {'dataset': table}
    if kind == 'save_records':
        table = parent['dataset']
        ref = route.entrance.reference
        if (route.entrance.case == 'records' and ref.metadata['selection_id'] == table.coverage.scope
                and ref.metadata['profile_id'] == d.profile):
            return {'group': (ref,)}
        stored = ctx.space.retain_records(profile=d.profile, dataset=table, selection=table.coverage.scope)
        return {'group': stored['references']}
    if kind == 'align':
        return Call(d.series, {'dataset': parent['dataset']}, property_parameters(goal, d))
    if kind == 'render':
        return _render(ctx, goal, d, parent)
    if kind == 'save_product':
        rendered = parent['representation']
        profile = goal.parameters.get('format', 'csv')
        scope = goal.scope or 'view-' + fingerprint((d.product, parent['basis'], goal.parameters))[:20]
        info = dict(coverage=parent['assessment'].status, media_type=rendered.media_type,
                    input_identities=parent['basis'], representation=fingerprint(rendered))
        if d.issue:
            info.update(issue=d.issue, source=d.series)
        return {'group': ctx.space.publish_product(d.product, scope,
                                                   {'table.' + profile: rendered.data}, metadata=info)}
    raise ValueError('goals.unknown_step')


def finish(ctx, step, call, result):
    outputs = {key: result.output(key) for key in result.outputs}
    route = ctx.routes[step.owner]
    d = route.demand
    if step.kind == 'fetch':
        outputs['asset'] = _selection(call.inputs['selection'], d, ctx.request.known_at)
    if step.kind == 'extract':
        owner = service(ctx.space._catalog, d.series)
        if d.table:
            failures = {}
            tables = owner.native_tables(outputs['dataset'], failures=failures)
            return {'dataset': tables, 'table_failures': failures}
        table = owner.native(outputs['dataset'], profile=owner.default_profile(d.series), selection=route.mask)
        if table.series != d.series or table.issue != d.issue:
            raise ValueError('goals.occurrence_mismatch')
        outputs = {'dataset': table}
    if step.kind == 'render':
        dataset = call.inputs['dataset']
        tables = dataset if isinstance(dataset, tuple) else (dataset,)
        outputs['basis'] = [fingerprint(value) for value in tables]
    return outputs


def substitute(ctx, value):
    if isinstance(value, Ref):
        output = ctx.outputs[value.goal]
        if value.port == 'group':
            return tuple(ref for index in output.writes for ref in ctx.values[index]['group'])
        return ctx.values[output.value][value.port]
    if isinstance(value, Members):
        return tuple(substitute(ctx, ref) for ref in value.refs)
    if isinstance(value, Mapping):
        return {key: substitute(ctx, item) for key, item in value.items()}
    if isinstance(value, tuple):
        return tuple(substitute(ctx, item) for item in value)
    return value

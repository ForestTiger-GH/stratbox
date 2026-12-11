"""Compare concrete prepared plans across source checkouts in isolated processes.

The legacy import routes live only in this qualification script. Production has
one action model. Each fixture is prepared by both actual implementations; no
published count or authored graph substitutes for the resulting physical plan.

Usage:
    python scripts/compare_prepared_plans.py --baseline /path/to/0.27-checkout --output plans.json
"""
from __future__ import annotations

import argparse
from dataclasses import fields, is_dataclass
from datetime import datetime, timezone
from hashlib import sha1, sha256
import importlib
import json
from pathlib import Path
import subprocess
import sys

if __package__:
    from .qualification_inventory import git, structural
    from .qualification_evidence import PLAN_OMISSIONS, plan_summary, write_evidence
else:
    from qualification_inventory import git, structural
    from qualification_evidence import PLAN_OMISSIONS, plan_summary, write_evidence

BUILD = 'plan-regression-fixture'
# These are provenance or new passport fields; original task, port, effect,
# obligation, acceptance, target and selected-branch semantics stay comparable.
ENRICHMENT_FIELDS = frozenset({'diagnostic_contract', 'parameter_contracts', 'action_stage',
    'data_stages', 'applicability', 'intent_id', 'catalog_identity', 'schema_epoch',
    'effect_constraints', 'persistence', 'anchor', 'deferred_constraints',
    'input_persistence', 'selection_anchor', 'deferred_selection'})
IDENTITY_FIELDS = frozenset({'fingerprint', 'build_identity'})


def normalized(value, *, compact=False):
    if isinstance(value, dict):
        kind = value.get('type')
        passport = ENRICHMENT_FIELDS if kind in {'PreparedPlan', 'BoundCommand', 'PreparedScope'} else ()
        ignored = IDENTITY_FIELDS if kind == 'PreparedPlan' else ()
        result = {}
        for key, item in value.items():
            if key in ignored or compact and (key in passport or kind == 'PreparedScope' and key == 'target'):
                continue
            if key == 'capability_id' and kind in {'PreparedPlan', 'PreparedScope'}:
                key = 'action_id'
            result[key] = normalized(item, compact=compact)
        return result
    if isinstance(value, list):
        return [normalized(v, compact=compact) for v in value]
    return value


def source_identity(repository):
    digest = sha256()
    for path in sorted((repository / 'src' / 'stratbox').rglob('*')):
        if path.is_file() and '__pycache__' not in path.parts:
            relative = path.relative_to(repository).as_posix().encode()
            content = path.read_bytes()
            digest.update(len(relative).to_bytes(8, 'big') + relative)
            digest.update(len(content).to_bytes(8, 'big') + content)
    return digest.hexdigest()


def verify_source_archive(repository, archive, reference):
    """Verify every source blob against the supplied existing Git object."""
    process = subprocess.run(['git', 'ls-tree', '-r', '-z', reference, '--', 'src/stratbox'],
        cwd=repository, capture_output=True)
    if process.returncode:
        raise ValueError('The baseline Git reference cannot be resolved')
    expected = {}
    for item in process.stdout.split(b'\0'):
        if not item:
            continue
        metadata, path = item.split(b'\t', 1)
        _, kind, object_id = metadata.split(b' ', 2)
        if kind != b'blob':
            raise ValueError('A baseline source archive must consist of tracked file blobs')
        expected[path.decode()] = object_id.decode()
    actual = {}
    for path in (archive / 'src' / 'stratbox').rglob('*'):
        if path.is_file() and '__pycache__' not in path.parts:
            content = path.read_bytes()
            actual[path.relative_to(archive).as_posix()] = sha1(
                b'blob ' + str(len(content)).encode() + b'\0' + content).hexdigest()
    return {'reference': reference, 'commit': git(repository, 'rev-parse', reference + '^{commit}'),
        'tracked_files': len(expected), 'matched': bool(expected) and actual == expected,
        'missing_files': sorted(expected.keys() - actual.keys()),
        'extra_files': sorted(actual.keys() - expected.keys()),
        'changed_files': sorted(path for path in expected.keys() & actual.keys() if expected[path] != actual[path])}


def _imports(repository):
    sys.path.insert(0, str(repository / 'src'))
    current = (repository / 'src/stratbox/actions').is_dir()
    prefix = 'stratbox.actions' if current else 'stratbox.capabilities'
    model = importlib.import_module(prefix + '.model')
    catalog = importlib.import_module(prefix + '.catalog')
    preparation = importlib.import_module(prefix + '.preparation')
    if current:
        material = importlib.import_module('stratbox.shared.data.materials.carriers').Material
        dataset = importlib.import_module('stratbox.shared.data.datasets.models').SourceDataset
        physical = importlib.import_module('stratbox.shared.data.physical').WorkbookEvidence
        publication = importlib.import_module('stratbox.shared.data.publications').PublicationListing
    else:
        values = importlib.import_module('stratbox.shared.data.values')
        material, dataset, physical, publication = values.Material, values.SourceDataset, values.WorkbookEvidence, values.PublicationListing
    return current, model, catalog, preparation, material, dataset, physical, publication


def fixtures(repository):
    current, model, catalogs, preparation, Material, SourceDataset, WorkbookEvidence, PublicationListing = _imports(repository)
    from stratbox import __version__
    prepare = preparation.prepare
    records = []
    source_before = source_identity(repository)

    def add(name, identifier, **kwargs):
        request = {'action_id': identifier, **structural(kwargs)}
        try:
            plan = prepare(identifier, build_identity=BUILD, **kwargs)
        except Exception as error:
            records.append({'fixture': name, 'request': request, 'status': 'rejected',
                'exception_type': type(error).__name__, 'code': getattr(error, 'code', str(error))})
        else:
            if current:
                from stratbox.actions.preparation.verification import validate_catalog_binding
                selected = catalogs.catalog_snapshot(kwargs.get('catalog'), kwargs.get('domains'), kwargs.get('errors'))
                try:
                    validate_catalog_binding(plan, selected)
                except Exception as error:
                    binding = {'status':'rejected','exception_type':type(error).__name__,
                        'code':getattr(error,'code',str(error))}
                else:
                    binding = {'status':'admitted','catalog_identity':selected.identity}
            else:
                binding = {'status':'not_available_in_baseline'}
            tree = structural(plan)
            records.append({'fixture': name, 'request': request, 'status': 'prepared',
                'plan': normalized(tree), 'comparable_plan': normalized(tree, compact=True),
                'plan_identity': plan.fingerprint, 'binding_qualification':binding})

    for name, identifier, inputs in (
        ('value_encode', 'command.value.encode', {'value': (1, 2, 3)}),
        ('json_decode', 'command.json.decode', {'material': Material(b'{"value":7}')}),
        ('csv_decode', 'command.csv.decode', {'material': Material(b'key,value\na,7\n')}),
        ('workbook_decode', 'command.workbook.decode', {'material': Material(b'fixture-only')}),
    ):
        add(name, identifier, inputs=inputs)

    INT = model.PortContract('integer', int)
    leaf = model.CommandDefinition('command.fixture.echo', inputs={'value': INT}, outputs={'value': INT},
        method=model.MethodRef('operator:neg'))
    writer = model.CommandDefinition('command.fixture.write', inputs={'value': INT}, outputs={'value': INT},
        method=model.MethodRef('operator:neg'), effects=frozenset({'write'}))
    chain = model.OperationDefinition('operation.fixture.chain', inputs={'value': INT}, outputs={'value': INT},
        body=model.GraphBody((model.Call('one', leaf.id, {'value': model.InputRef('value')}),
            model.Call('two', leaf.id, {'value': model.OutputRef('one', 'value')})),
            {'value': model.OutputRef('two', 'value')}))
    effect = model.OperationDefinition('operation.fixture.obligation', inputs={'value': INT}, outputs={'value': INT},
        body=model.GraphBody((model.Call('one', leaf.id, {'value': model.InputRef('value')}),
            model.Call('save', writer.id, {'value': model.OutputRef('one', 'value')})),
            {'value': model.OutputRef('one', 'value')}, required_effects=('save',)))
    mapped = model.OperationDefinition('operation.fixture.map', outputs={'items': model.PortContract('items', tuple)},
        body=model.GraphBody((model.MapCall('map', leaf.id, (1, 2, 3), item_input='value',
            output_port='value', window=2, max_items=3),), {'items': model.OutputRef('map', 'items')}))
    repeated = model.OperationDefinition('operation.fixture.repeat', inputs={'value': INT}, outputs={'value': INT},
        body=model.GraphBody((model.RepeatUntil('repeat', model.GraphBody((model.Call('step', leaf.id, {'value': model.InputRef('value')}),), {'value': model.OutputRef('step', 'value')}), model.InputRef('value'),
            state_input='value', state_output='value', max_passes=3),),
            {'value': model.OutputRef('repeat', 'value')}))
    cls = catalogs.ActionCatalog if current else catalogs.Catalog
    custom = cls({v.id: v for v in (leaf, writer, chain, effect, mapped, repeated)})
    for name, action, values in (('chain', chain, {'value': 7}), ('required_effect', effect, {'value': 7}),
            ('map', mapped, {}), ('repeat', repeated, {'value': 7})):
        add(name, action.id, catalog=custom, domains=catalogs.DomainCatalog({}), inputs=values)

    domains = catalogs.load_domains()
    from stratbox.shared.identity import ByteIdentity
    from stratbox.shared.data.source_context import SourceUse, SourceCoordinate
    targets = {'cbr': 'cbr.project_finance.escrow', 'fns': 'fns.sme',
        'minfin': 'minfin.fedbud.annex3.monthly', 'frank_rg': 'frg.express.issuance',
        'rosstat': 'rosstat.short_term_indicators'}
    for domain, target in targets.items():
        use = SourceUse(SourceCoordinate(target, material_identity=ByteIdentity.of(target.encode())),
            'interpreted_source', 'domain_validated')
        retained = SourceDataset(target, (), source_uses=(use,))
        add(domain + '_retained_cut', 'scenario.series.refresh', target=target, inputs={'dataset': retained})
        add(domain + '_retained_effect', 'scenario.series.refresh', target=target,
            inputs={'dataset': retained, 'destination': 'retained-fixture.json'}, outputs=('dataset',))
        physical = WorkbookEvidence(Material(b'fixture-only', source_id=target), None)
        add(domain + '_physical_cut', 'operation.series.extract_workbook', target=target,
            inputs={'physical': physical})
        if domain not in {'frank_rg', 'rosstat'}:
            add(domain + '_source_check', 'operation.source.check', target=target,
                inputs={'listing': PublicationListing(domain, ())})
    for target in ('cbr.project_finance.escrow', 'fns.sme', 'minfin.fedbud.annex3.monthly'):
        add(target + '_refresh', 'scenario.series.refresh', target=target)
    spec = model.CommandSpec(model.MethodRef('operator:neg'))
    commands = {name: spec for name in ('command.table.extract', 'command.table.interpret')}
    document = model.SeriesSpec('DOC', model.PublicationSpec('DOC', formats=frozenset({'doc'})), model.ObservationSemantics(), commands)
    archive = model.SeriesSpec('ZIP', model.PublicationSpec('ZIP', formats=frozenset({'zip'}), settings={'archive_mode':'workbook_collection'}), model.ObservationSemantics(), commands)
    synthetic = catalogs.DomainCatalog({'fixture': model.DomainSpec('fixture', {}, {'DOC': document, 'ZIP': archive})})
    add('document_conversion', 'operation.series.extract_document', domains=synthetic, target='DOC',
        inputs={'material': Material(b'fixture-only', source_id='DOC')})
    add('archive_selection', 'operation.series.extract_archive', domains=synthetic, target='ZIP',
        inputs={'material': Material(b'fixture-only', source_id='ZIP')})
    generic = model.SeriesSpec('GENERIC_ZIP', model.PublicationSpec('GENERIC_ZIP', formats=frozenset({'zip'})),
        model.ObservationSemantics(), commands)
    generic_domains = catalogs.DomainCatalog({'fixture': model.DomainSpec('fixture', {}, {'GENERIC_ZIP': generic})})
    add('generic_archive_member_dispatch', 'operation.series.extract_archive', domains=generic_domains,
        target='GENERIC_ZIP', inputs={'material': Material(b'fixture-only', source_id='GENERIC_ZIP')})
    standard = catalogs.standard_action_catalog() if current else catalogs.standard_catalog()
    managed_products = 'operation.product.build' in standard.definitions
    # Every authored composite receives a concrete plan, including calculation,
    # retention, release and member-composition routes outside source refresh.
    from stratbox.shared.data.dbf import DBFPreservationPolicy
    TimeSeries = importlib.import_module('stratbox.shared.data.timeseries' if current
        else 'stratbox.shared.data.values').TimeSeries
    source_id = 'cbr.project_finance.escrow'
    use = SourceUse(SourceCoordinate(source_id, material_identity=ByteIdentity.of(source_id.encode())),
        'interpreted_source', 'domain_validated')
    dataset = SourceDataset(source_id, (), source_uses=(use,))
    series = TimeSeries({}, ('2026-01', '2026-02'), (1, 2), 'RUB', 'monthly', 'stock', source_uses=(use,))
    for identifier, inputs, target, parameters in (
        ('operation.material.receive', {'locator':'https://publisher.example/material','destination':'received.bin'}, source_id, {}),
        ('operation.timeseries.adjust', {'series':series}, None, {}),
        ('operation.calculation.apply_table', {'table':dataset}, None, {}),
        ('operation.constraints.restore', {'datasets':()}, 'cbr.sors', {}),
        ('operation.product.retain', {'dataset':dataset,'destination':'product.xlsx'}, 'cbr.escrow.history', {}),
        ('operation.release.publish', {'members':()}, None, {}),
        ('operation.series.extract_structured', {'material':Material(b'{}',source_id=source_id)}, source_id, {'format':'json'}),
        ('operation.observations.align', {'dataset':dataset}, None, {}),
        ('operation.dataset.ingest', {'dataset':dataset,'destination':'dataset'}, None, {}),
        ('operation.calculate.change', {'observations':dataset}, None, {}),
        ('operation.calculate.ratio', {'numerator':dataset,'denominator':dataset}, None, {}),
        ('operation.calculate.formula', {'dataset':dataset}, None, {}),
        ('operation.calculate.index', {'observations':dataset}, None, {}),
        ('operation.calculate.flow', {'observations':dataset}, None, {}),
        ('operation.archive.retain', {'members':(Material(b'one'),Material(b'two')),'destination':'members.zip'}, None, {}),
        ('operation.dbf.export_csv', {'material':Material(b'fixture-only'),'policy':DBFPreservationPolicy(),'destination':'export'}, None, {}),
        ('operation.observations.history', {'datasets':(dataset,),'policy':{}}, None, {}),
        ('scenario.analysis.prepare', {'dataset':dataset}, source_id, {}),
        ('scenario.release.publish', {'members':()}, None, {}),
        ('cascade.sources.refresh', {'members':({'target':source_id,'inputs':{'dataset':dataset}},)}, None, {}),
        ('cascade.analysis.release', {'members':({'target':source_id,'inputs':{'dataset':dataset},
            'parameters':{'product_target':'cbr.escrow.history'}},),'member_destination':'member.xlsx'}, None, {}),
    ):
        if managed_products and identifier in {'operation.release.publish', 'scenario.release.publish', 'cascade.analysis.release'}:
            continue
        actual = identifier
        if identifier in {'operation.product.retain', 'operation.archive.retain'} and identifier not in standard.definitions:
            actual = identifier.removesuffix('retain') + 'publish'
        add(identifier, actual, inputs=inputs, target=target, parameters=parameters)
    if managed_products:
        if __package__:
            from .product_plan_fixtures import add_managed_products
        else:
            from product_plan_fixtures import add_managed_products
        add_managed_products(add, catalogs, dataset, BUILD)
    identifier = 'operation.processing.apply'
    if identifier in standard.definitions:
        from stratbox.shared.data.processing import (
            ProcessingAssessment, ProcessingDecision, SourceStateKey, StateProjectionCheckpoint,
        )
        decision = ProcessingDecision(SourceStateKey('fixture.processing'), 'representation',
            'retain', ('representation_missing',), action_id='command.value.encode')
        assessment = ProcessingAssessment('fixture.processing.goal',
            datetime(2026, 12, 1, tzinfo=timezone.utc), (decision,),
            StateProjectionCheckpoint('fixture.processing.stream', 0))
        add('processing_apply', identifier, inputs={'assessment': assessment,
            'requests': ({'inputs': {'value': dataset}, 'result_port': 'representation'},)})
    else:
        records.append({'fixture': 'processing_apply', 'request': {'action_id': identifier},
            'status': 'absent', 'reason': 'The selected comparison catalog has no finite processing-application operation.'})
    return {'repository': str(repository), 'model': 'actions' if current else 'capabilities',
        'package_version': __version__,
        'commit': git(repository, 'rev-parse', 'HEAD') if git(repository, 'rev-parse', '--show-toplevel') == str(repository) else None,
        'normalization': {'identity_fields': sorted(IDENTITY_FIELDS), 'passport_fields': sorted(ENRICHMENT_FIELDS),
            'renamed_fields': {'PreparedPlan.capability_id':'action_id', 'PreparedScope.capability_id':'action_id'},
            'scope_target': 'Added factual target metadata remains visible in full plans; bound command targets stay in execution comparison.'},
        'source_before_sha256': source_before, 'source_after_sha256': source_identity(repository),
        'composite_ids': sorted(identifier for identifier, definition in standard.definitions.items() if definition.kind != 'command'),
        'fixtures': records}


def differences(left, right, path=''):
    if type(left) is not type(right):
        return [{'path': path, 'before': left, 'after': right}]
    if isinstance(left, dict):
        result = []
        for key in sorted(left.keys() | right.keys()):
            if key not in left or key not in right:
                result.append({'path': path + '/' + key, 'before': left.get(key), 'after': right.get(key)})
            else:
                result.extend(differences(left[key], right[key], path + '/' + key))
        return result
    if isinstance(left, list):
        if len(left) != len(right):
            return [{'path': path, 'before': left, 'after': right}]
        return [difference for i, (a, b) in enumerate(zip(left, right)) for difference in differences(a, b, path + '/' + str(i))]
    return [] if left == right else [{'path': path, 'before': left, 'after': right}]


_REVIEWED_PRODUCERS = {
    **{identifier: ['artifact_representation'] for identifier in (
        'command.value.encode', 'command.artifact.commit', 'command.view.prepare',
        'command.product.render', 'command.dataset.ingest', 'command.archive.pack',
        'command.artifact.materialize', 'command.dbf.export_csv')},
    'command.observations.validate': ['valid_observations'],
    'command.observations.merge': ['valid_observations'],
    'command.observations.resolve_revisions': ['valid_observations'],
    'command.observations.select': ['coverage_evaluated', 'expected_coverage', 'valid_observations'],
}


def _at(value, pointer):
    for token in pointer.split('/')[1:]:
        token = token.replace('~1', '/').replace('~0', '~')
        value = value[int(token)] if isinstance(value, list) else value[token]
    return value


def lifecycle_difference(difference, current_plan):
    """Review finite metadata additions without hiding policy or authority.

    Selected rules must bind the exact current method and target. Unknown or
    broadened producers, nonempty new requirements and other policy changes
    remain subject to separate explicit review.
    """
    path, before, after = (difference[key] for key in ('path', 'before', 'after'))
    if path.endswith('/qualification_requirements') and before is None and after == []:
        return 'The port now explicitly declares an empty qualification-requirement tuple; it adds no scientific guarantee and changes no pre-existing restriction.'
    if path.endswith('/assessment/status') and before == 'complete' and after == 'unknown':
        return 'An unevaluated synthetic input now carries explicit unknown assessment instead of the former implicit complete default. Actual execution still requires the declared scientific proof.'
    if path.endswith(('/observation', '/calendar_rule')) and before is None and after is None:
        return 'The new explicit optional evidence/rule field is absent. Its null value grants no observation closure or calendar competence.'
    if path.endswith('/element_types') and before == [] and after == [{'python_type': 'SourceDataset'}]:
        return 'The scientific collection entrance now explicitly restricts its actual elements to SourceDataset; it removes the former untyped collection admission.'
    if path.endswith('/command/qualification_producers') and before is None:
        command = _at(current_plan, path.rsplit('/', 1)[0])
        expected = _REVIEWED_PRODUCERS.get(command['id'], [])
        if after == expected:
            return 'The authored command declares its reviewed finite qualification-producer kinds. Runtime admission still verifies exact inputs, subject, scope and proof; the complete declaration remains visible.'
    if path.endswith('/command/semantic_rules') and before is None and isinstance(after, list):
        command = _at(current_plan, path.rsplit('/', 1)[0])
        target = command.get('target')
        target_id = target.get('id') if isinstance(target, dict) else target
        method = command.get('method', {}).get('locator')
        if after and (not isinstance(target_id, str) or not isinstance(method, str)):
            return None
        allowed_kinds = {'valid_observations', 'compatible_layout', 'source_attribution',
            'scientific_derivation', 'artifact_representation', 'integrated_mapping',
            'calculation_applicability'}
        valid = all(isinstance(rule, dict) and rule.get('type') == 'RuleDefinition' and rule.get('kind') in allowed_kinds
            and rule.get('producer_ids') == [method]
            and rule.get('proof_kinds') == ['value.canonical', 'value.manifest']
            and rule.get('scope') == {'type': 'ScopeRef', 'kind': 'source', 'key': target_id, 'members': []}
            and isinstance(rule.get('ref'), dict) and rule['ref'].get('type') == 'RuleRef'
            and rule['ref'].get('rule_id') == target_id + '.' + command['id'].removeprefix('command.')
            and isinstance(rule['ref'].get('identity'), str) and len(rule['ref']['identity']) == 64
            and all(char in '0123456789abcdef' for char in rule['ref']['identity'])
            for rule in after)
        if valid:
            return 'The selected immutable domain snapshot binds reviewed rule kinds to this exact method and target, with canonical/manifest proof profiles. Binding admission verifies the snapshot; full rule contents stay in the comparison. Scientific outcomes require separate executed evidence.'
    return None


def composite_coverage(capture):
    """Link each standard composite to actual prepared root or nested scopes."""
    covered = {identifier: set() for identifier in capture['composite_ids']}
    def visit(value, fixture):
        if isinstance(value, dict):
            if value.get('type') in {'PreparedPlan', 'PreparedScope'} and value.get('action_id') in covered:
                covered[value['action_id']].add(fixture)
            for item in value.values():
                visit(item, fixture)
        elif isinstance(value, list):
            for item in value:
                visit(item, fixture)
    for row in capture['fixtures']:
        if row['status'] == 'prepared':
            visit(row['plan'], row['fixture'])
    return [{'action_id': identifier, 'fixtures': sorted(fixtures), 'status': 'prepared' if fixtures else 'uncovered'}
        for identifier, fixtures in sorted(covered.items())]


def run_checkout(repository):
    process = subprocess.run([sys.executable, __file__, '--capture', str(repository)],
        capture_output=True, text=True, cwd=repository, timeout=180)
    if process.returncode:
        raise RuntimeError(process.stderr[-12000:])
    return json.loads(process.stdout)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', type=Path)
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--baseline-ref', help='Existing Git object used to verify the extracted baseline source files.')
    parser.add_argument('--current', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path)
    args = parser.parse_args(argv)
    if args.capture is not None:
        print(json.dumps(fixtures(args.capture.resolve()), sort_keys=True))
        return 0
    if args.baseline is None or args.output is None:
        parser.error('--baseline and --output are required')
    baseline, current = run_checkout(args.baseline.resolve()), run_checkout(args.current.resolve())
    baseline_verification = verify_source_archive(args.current.resolve(), args.baseline.resolve(), args.baseline_ref) if args.baseline_ref else None
    previous = {row['fixture']: row for row in baseline['fixtures']}
    comparison = []
    for row in current['fixtures']:
        before = previous.get(row['fixture'], {'status': 'absent'})
        delta = differences(before.get('comparable_plan'), row.get('comparable_plan'))
        for difference in delta:
            path = difference['path']
            if (path.endswith('/action_id') and (difference['before'], difference['after']) in {
                    ('operation.product.publish', 'operation.product.retain'),
                    ('operation.archive.publish', 'operation.archive.retain')}):
                difference['disposition'] = 'The exact one-shot physical retention route has an explicit retention name. Its remaining prepared execution structure is compared without omitting differences.'
            elif before['status'] == 'absent' and row['status'] == 'prepared' and row['fixture'] in {
                    'operation.product.build', 'operation.product.member', 'scenario.product.member', 'operation.delivery.deliver'}:
                difference['disposition'] = 'An independently declared managed-product obligation is newly prepared through the ordinary compiler; it has no baseline execution counterpart.'
            elif row['fixture'] in {'operation.release.publish', 'scenario.release.publish', 'cascade.analysis.release'} and row['status'] == 'prepared' and current['package_version'] != baseline['package_version']:
                difference['disposition'] = 'Canonical edition publication now replaces the previous physical manifest write; exact edition, independent requirements and publication-token obligations are deliberately visible in the plan.'
            elif row['fixture'] == 'processing_apply' and before['status'] == 'absent' and row['status'] == 'prepared':
                difference['disposition'] = 'The admitted finite processing-application operation compiles one explicit value-encoding decision through the ordinary compiler; it is an added contract with no baseline execution counterpart.'
            elif (reviewed := lifecycle_difference(difference, row.get('comparable_plan'))):
                difference['disposition'] = reviewed
            elif row['fixture'] == 'generic_archive_member_dispatch' and before.get('exception_type') == 'RecursionError' and row['status'] == 'prepared':
                difference['disposition'] = 'Generic archive members now clear the parent ZIP format and select their own bounded leaf-format dispatch; the baseline compiler recursed without termination.'
            elif row['fixture'] == 'cascade.analysis.release' and before.get('code') == 'graph.port_mismatch:members' and row['status'] == 'prepared':
                difference['disposition'] = 'Release membership now explicitly admits the typed result_collection produced by member composition. The baseline rejected this authored cascade before execution.'
            elif path.endswith('/target') and isinstance(difference['before'],str) and isinstance(difference['after'],dict) and difference['after'].get('id') == difference['before'] and difference['after'].get('type') in {'SeriesTarget','FeedTarget','CalculationTarget','ProductTarget'}:
                difference['disposition'] = 'The same target identity is now resolved to its explicit domain-record kind.'
            elif '/input_guards/' in path and path.endswith('/contract/value_type/python_type') and difference['before'] == 'object' and difference['after'] == 'SourceDataset':
                difference['disposition'] = 'Retained-dataset entrances now enforce the actual typed dataset contract.'
            elif '/input_guards/' in path and path.endswith('/contract/required') and difference['before'] is False and difference['after'] is True:
                difference['disposition'] = 'A supplied physical entrance is a required proof for the selected recipe cut.'
            elif path.endswith('/alternatives') and ('/input_guards/' in path or '/inputs/members/' in path) and difference['before'] == [] and difference['after'] == ['result_collection']:
                difference['disposition'] = 'Release membership explicitly admits the collected result type; individual acceptance and retention obligations still govern publication.'
            elif path.endswith('/output_contracts/product/required') and difference['before'] is True and difference['after'] is False:
                difference['disposition'] = 'The product value is optional when the caller enters through an already retained artifact; required publication effects and the requested reference remain in the plan.'
            elif path.endswith('/output_contracts/dataset/value_type') and difference['before'] == {'python_type':'SourceDataset'} and difference['after'] == [{'python_type':'SourceDataset'},{'python_type':'DerivedDataset'},{'python_type':'IntegratedDataset'}]:
                difference['disposition'] = 'The validation output declares the concrete source, derived and integrated dataset carriers that its handler preserves.'
            elif '/input_guards/' in path and path.endswith('/contract/value_type') and isinstance(difference['before'], dict) and difference['after'] == [difference['before']]:
                difference['disposition'] = 'The merged entrance expresses its unchanged single accepted Python type as a one-member tuple.'
            elif '/command/parameters/' in path and path.rsplit('/', 1)[-1] in {'archive_depth','acquisition_kind'} and difference['after'] is None:
                difference['disposition'] = 'Recipe selection controls are consumed during preparation and no longer leak into unrelated command parameters.'
            elif path.endswith('/command/logical_output') and difference['before'] is None and isinstance(difference['after'], dict) and difference['after'].get('type') == 'LogicalOutputPolicy':
                difference['disposition'] = 'The selected action now seals its explicit logical-output attribution and evidence-authority policy. This replaces universal-executor action-ID dispatch; the complete added policy remains visible for review.'
            elif path.endswith('/command/qualified_method') and difference['before'] is None and type(difference['after']) is bool:
                difference['disposition'] = 'The plan now seals whether the method is selected from the trusted scientific catalog. Evidence authority consumes this admitted qualification instead of parsing a concrete command ID.'
            else:
                difference['disposition'] = 'REVIEW_REQUIRED'
        comparison.append({'fixture': row['fixture'], 'before_status': before['status'], 'after_status': row['status'],
            'equivalent_execution_structure': not delta and row['status'] == before['status'] == 'prepared',
            'differences': delta, 'unexplained_differences': sum(v['disposition']=='REVIEW_REQUIRED' for v in delta), 'before_failure': before.get('code'), 'after_failure': row.get('code')})
    report = {'schema': 'stratbox.prepared-plan-comparison/1', 'baseline': baseline, 'current': current,
        'harness_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'baseline_ref_verification': baseline_verification,
        'composite_coverage': {'baseline': composite_coverage(baseline), 'current': composite_coverage(current)},
        'comparison': comparison, 'counts': dict(prepared_before=sum(v['status']=='prepared' for v in baseline['fixtures']),
        prepared_after=sum(v['status']=='prepared' for v in current['fixtures']), fixtures=len(comparison),
        equivalent=sum(v['equivalent_execution_structure'] for v in comparison),
        unexplained_differences=sum(v['unexplained_differences'] for v in comparison)),
        'limits': ['These fixtures compare actual prepared plans, not execution or scientific-result equality.',
            'Passport additions remain visible in the full plans; only the documented fields are omitted from execution comparison.']}
    report['source_unchanged'] = all(v['source_before_sha256']==v['source_after_sha256'] for v in (baseline,current))
    report['counts']['composites_prepared_before'] = sum(row['status']=='prepared' for row in report['composite_coverage']['baseline'])
    report['counts']['composites_prepared_after'] = sum(row['status']=='prepared' for row in report['composite_coverage']['current'])
    report['counts']['uncovered_composites'] = [row['action_id'] for row in report['composite_coverage']['current'] if row['status']=='uncovered']
    report['counts']['binding_admission_failures'] = [row['fixture'] for row in current['fixtures']
        if row.get('binding_qualification', {}).get('status') != 'admitted']
    summary = write_evidence(args.output, report, plan_summary(report), omissions=PLAN_OMISSIONS)
    print(json.dumps({'output': str(args.output), 'full_evidence': summary['full_evidence'], 'counts': report['counts']}))
    return int(not report['source_unchanged'] or report['counts']['unexplained_differences'] > 0
        or report['counts']['prepared_after'] != report['counts']['fixtures']
        or bool(report['counts']['uncovered_composites'])
        or bool(report['counts']['binding_admission_failures'])
        or baseline_verification is not None and not baseline_verification['matched'])


if __name__ == '__main__':
    raise SystemExit(main())

"""Only additive, disjoint register classes on one native occurrence may form subtotals."""
from collections import defaultdict

from stratbox.actions.model.domains import CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.lifecycle import author_calculation
from stratbox.domains.fns.common.bindings import OPERANDS, columns
from stratbox.domains.fns.common.indicators import FORMULA, MEMBERS, SME, USES
from stratbox.domains.fns.methods.records import native, project
from stratbox.domains.fns.methods.validation.sme import require_consistent
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.coverage import StatisticalCoverage
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.shared.data.harmonisation.evaluate import basis
from stratbox.shared.errors import StratboxValueError


_TARGETS = {'M02': 'cnt_ul_total', 'M03': 'cnt_ip_total',
            'M10': 'all_micro', 'M11': 'all_mini', 'M12': 'all_normal'}
_NAMES = {'legal_entity.all': 'M02', 'individual_entrepreneur.all': 'M03',
          'all.micro': 'M10', 'all.small': 'M11', 'all.medium': 'M12'}
REVISION = FORMULA + '.v1'


def subtotal(dataset, member):
    member = _NAMES.get(member, member)
    if member not in OPERANDS:
        raise StratboxValueError('formula.expression_not_admitted')
    source = basis(dataset) if isinstance(dataset, StatisticalTable) else native(dataset)
    if source.series != SME or source.definition != SME + '.native.v1':
        raise StratboxValueError('formula.semantic_mismatch')
    rules = columns(SME, source.issue)
    groups = defaultdict(dict)
    for row in source.rows:
        if (row['period'] != source.issue or row['unit'] != 'count' or row['scale'] != 1
                or rules.get(row['metric']) != (row['member'], row['alias'])):
            raise StratboxValueError('formula.semantic_mismatch')
        key = tuple(row[name] for name in ('period', 'level', 'region_code', 'region_name', 'perimeter'))
        if row['member'] in groups[key]:
            raise StratboxValueError('formula.duplicate_operand')
        groups[key][row['member']] = row
    if not groups:
        raise StratboxValueError('formula.no_eligible_group')
    expected = OPERANDS[member]
    target = _TARGETS[member]
    method = fingerprint((REVISION, member, expected))
    parents, results, published = [], [], 0
    for key, group in sorted(groups.items()):
        values = {row['metric']: row['value'] for row in group.values() if row['value_status'] == 'reported'}
        protected = {row['metric'] for row in group.values() if row['value_status'] != 'reported'}
        try:
            checks = require_consistent(values, protected=protected)
        except ValueError as exc:
            raise StratboxValueError('formula.semantic_mismatch') from exc
        check = next(item for item in checks if item.identity == target)
        if check.status == 'verified':
            published += 1
            continue
        if (check.status != 'derived' or member in group
                or member in ('M02', 'M03') and source.semantics.get('profile') != 'R4'
                or any(name not in group or group[name]['value_status'] != 'reported' for name in expected)):
            raise StratboxValueError('formula.operand_missing')
        operands = tuple((name, group[name]['value'], group[name]['evidence_ref'],
                          fingerprint((source.edition, key, name, group[name]['value'], group[name]['evidence_ref'])))
                         for name in expected)
        parents.extend(item[-1] for item in operands)
        evidence = fingerprint((method, operands))
        period, level, code, label, perimeter = key
        results.append(dict(coordinate=member + '/' + fingerprint(key), period=period, level=level,
            region_code=code, region_name=label, perimeter=perimeter, metric=target, member=member,
            alias=target, value=check.candidate, unit='count', scale=1, value_status='derived',
            evidence_ref=evidence, raw_token=None, operands=operands))
    if published:
        if results:
            raise StratboxValueError('formula.semantic_mismatch')
        return project(source, (member,))
    identifiers = tuple(row['coordinate'] for row in results)
    coverage = StatisticalCoverage(fingerprint((FORMULA, member, source.coverage.scope)), identifiers,
        identifiers, controls=('Q5' if member.startswith('M1') else 'Q1' if member == 'M02' else 'Q2',),
        eligible_uses=USES)
    return StatisticalTable('derived', SME, source.issue, source.edition, 'subtotal.' + member,
        tuple(results), ('coordinate',), coverage, origin=source.identity, method=method,
        definition=MEMBERS[member].indicator_id + '.v1', parents=tuple(parents),
        semantics=dict(profile='RD', formula=REVISION, member=member, operand_roles=expected,
                       source_profile=source.semantics['profile'], dimensions=MEMBERS[member].dimension_values))


def calculate(inputs, settings, context):
    return {'dataset': subtotal(inputs['dataset'], context.parameters.get('member'))}


SETTINGS = {'semantic_profile': 'scientific', 'formula': REVISION, 'operands': OPERANDS}
REGISTER_SUBTOTALS = author_calculation(CalculationSpec(FORMULA, commands={
    'command.calculate.formula': CommandSpec(MethodRef(
        'stratbox.domains.fns.calculations.register_subtotals:calculate'), SETTINGS)},
    input_topology='single_series', settings=SETTINGS,
    semantics={'required_measure_kind': 'stock', 'same_period_and_perimeter': True,
               'output_meaning': 'disjoint_register_subtotal'}),
    scientific_scope='A subtotal over the disjoint published SME register classes of one source occurrence.',
    limitations=('Protected and unexplained blanks remain unavailable.', 'No residual reconstruction.'),
    mode='scientific')

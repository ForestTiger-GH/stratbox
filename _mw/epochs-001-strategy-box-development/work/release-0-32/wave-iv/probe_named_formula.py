"""Probe a finite named-component sum and inspect explicit quantity aliases.

The named sum supplies controlled arithmetic evidence, not a generic economic
aggregation rule or publisher certificate. Quantity aliases are reported as
observed; the primary semantic reader's precedence is recorded separately.
"""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, localcontext
from hashlib import sha256
import json
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parents[5]
WORK = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]

from qualification_inventory import source_digest
from stratbox.actions.model import CalculationSpec, CommandSpec, DomainSpec, MethodRef
from stratbox.sdk import StrategyBox
from stratbox.shared.build import implementation_identity
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.calculations import FormulaSpec
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.qualifications import assess_applicability, operand_semantics

TARGET = 'fixture.finite_components.sum'


def row(metric, amount, *, period='2026-02-01', kind='stock', unit='RUB', alias=False):
    value = {'metric': metric, 'measure_kind': kind, 'unit': unit, 'scale': Decimal(1),
        'period_kind': 'as_of', 'period': period, 'frequency': 'monthly',
        'subject_namespace': 'fixture.entity', 'subject': 'entity-a', 'dimensions': {},
        'perimeter': 'fixture.exact.two_components', 'definition_identity': 'fixture.component:' + metric,
        'methodology_identity': 'fixture.explicit_named_rule',
        'reference_identity': 'fixture.single_entity_scope', 'value_status': 'reported',
        'value': Decimal(amount)}
    if alias:
        value['quantity_kind'] = kind
    return value


def reference_fields(reference):
    return {name: getattr(reference, name) for name in ('stream_id', 'accepted_value_id', 'value_identity')}


def run():
    frozen = json.loads((WORK / 'evidence/final/source-freeze.json').read_text())
    source_before, script_before = source_digest(ROOT), sha256(Path(__file__).read_bytes()).hexdigest()
    if source_before != frozen['source_sha256']:
        raise ValueError('The selected source differs from the final freeze.')
    build = implementation_identity()
    checks, details, quantity = {}, {}, []
    components = (
        row('component.a', '1000000000000000000000000.0001'),
        row('component.b', '2.0002'),
    )
    formula = FormulaSpec('a + b', {'a': 'component.a', 'b': 'component.b'}, 'component.named_sum', 'RUB')
    binding = CommandSpec(MethodRef('stratbox.core.commands.calculations:calculate_formula'), formula)
    domain = DomainSpec('fixture.finite_components', {}, {}, calculations={
        TARGET: CalculationSpec(TARGET, {'command.calculate.formula': binding})})
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(domain,))
        semantics = tuple(operand_semantics(value) for value in components)
        checks['actual_named_operands_applicable'] = assess_applicability('formula', semantics).outcome == 'pass'
        dataset = SourceDataset(TARGET, components,
            assessment=Assessment('complete', qualifications={'scientific', 'validated', 'disjoint'}))
        with localcontext() as caller_context:
            caller_context.prec = 3
            with box.invoke('command.calculate.formula', target=TARGET,
                    inputs={'dataset': dataset}, snapshot=snapshot) as result:
                checks['actual_standard_sdk_formula_succeeded'] = result.outcome == 'succeeded'
                details.update(outcome=result.outcome, diagnostic_codes=list(result.diagnostic_codes))
                if result.outcome == 'succeeded':
                    output = result.output('dataset')
                    output_row = output.rows[0]
                    reference = result.accepted_use('dataset')
                    claims = box.evidence.qualifications(reference)
                    checks['exact_decimal_sum_under_caller_precision3'] = (
                        output_row['value'] == Decimal('1000000000000000000000002.0003'))
                    checks['declared_two_components_bound_once'] = (
                        len(components) == len(formula.operands) == len(set(formula.operands.values())) == 2
                        and tuple(output_row['formula_inputs']) == ('component.a', 'component.b'))
                    checks['exact_output_grain_unit_and_status'] = (
                        output_row['subject'] == 'entity-a' and output_row['subject_namespace'] == 'fixture.entity'
                        and output_row['period'] == '2026-02-01'
                        and output_row['perimeter'] == 'fixture.exact.two_components'
                        and output_row['unit'] == 'RUB' and output_row['scale'] == 1
                        and output_row['measure_kind'] == 'stock' and output_row['value_status'] == 'derived')
                    checks['canonical_accepted_occurrence_and_body'] = (
                        box.evidence.accepted(reference)['accepted_use_ref'] == reference
                        and box.evidence.value(reference) == output)
                    checks['caller_flags_grant_no_scientific_or_publisher_claim'] = not claims.claims
                    details.update(expression=formula.expression, operand_metrics=list(formula.operands.values()),
                        input_values=[str(value['value']) for value in components],
                        input_value_statuses=[value['value_status'] for value in components],
                        expected_value='1000000000000000000000002.0003', actual_value=str(output_row['value']),
                        unit=output_row['unit'], measure_kind=output_row['measure_kind'],
                        accepted_use=reference_fields(reference), accepted_claims=len(claims.claims))
            # Both aliases agree at input; inspect how the actual standard
            # command describes the changed quantity in its canonical output.
            for action, rows in (
                ('command.calculate.change', (
                    row('fixture.balance', '100.0001', period='2026-01-01', alias=True),
                    row('fixture.balance', '100.0003', alias=True))),
                ('command.calculate.index', (row('fixture.index', '105.2500', kind='index', unit='percent', alias=True),)),
            ):
                with box.invoke(action, inputs={'observations': SourceDataset('fixture.quantity_alias', rows,
                        assessment=Assessment('complete'))}) as result:
                    observation = {'action': action, 'outcome': result.outcome,
                        'diagnostic_codes': list(result.diagnostic_codes)}
                    if result.outcome == 'succeeded':
                        output = result.output('dataset')
                        actual = output.rows[0]
                        reference = result.accepted_use('dataset')
                        observation.update(value=str(actual['value']), measure_kind=actual.get('measure_kind'),
                            quantity_kind=actual.get('quantity_kind'),
                            semantic_reader_quantity_kind=operand_semantics(actual).quantity_kind,
                            unit=actual.get('unit'), scale=str(actual.get('scale')),
                            contradictory_aliases=actual.get('measure_kind') != actual.get('quantity_kind'),
                            accepted_use=reference_fields(reference),
                            canonical_body_equal=box.evidence.value(reference) == output,
                            accepted_claims=len(box.evidence.qualifications(reference).claims))
                    quantity.append(observation)
        generic = assess_applicability('aggregate', semantics)
        checks['generic_aggregation_not_qualified_without_disjoint_proof'] = (
            generic.outcome not in {'pass', 'conditional'}
            and any(finding.code == 'qualification.disjoint_coverage_proof_required'
                for finding in generic.findings))
        details['generic_aggregate_outcome'] = generic.outcome
        details['generic_aggregate_finding_codes'] = [finding.code for finding in generic.findings]
    source_after = source_digest(ROOT)
    unchanged = source_after == source_before and sha256(Path(__file__).read_bytes()).hexdigest() == script_before
    checks['source_and_harness_unchanged'] = unchanged
    common = {'source_sha256': source_before, 'source_after_sha256': source_after,
        'script_sha256': script_before, 'script_file': 'probe_named_formula.py',
        'build_identity': build, 'python': platform.python_version(),
        'recorded_at': datetime.now(timezone.utc).isoformat()}
    formula_report = {**common, 'schema': 'stratbox.wave-iv-named-formula-probe/1',
        'status': 'passed' if all(checks.values()) else 'failed', 'checks': checks, 'observations': details,
        'limits': ['Finite synthetic named-component addition; the exact two input metrics and expression define this arithmetic purpose.',
            'No claim of economic disjointness, closed publisher membership or generic aggregation competence.',
            'Caller complete/scientific/disjoint labels establish no accepted scientific qualification.',
            'No timing distribution, resource-scale or historical publisher claim.']}
    conflicts = [value for value in quantity if value.get('contradictory_aliases')]
    quantity_report = {**common, 'schema': 'stratbox.wave-iv-quantity-propagation-probe/1',
        'status': 'contradictory_quantity_aliases_observed' if conflicts else 'no_quantity_alias_conflict_observed',
        'source_unchanged': unchanged, 'observations': quantity,
        'finding': 'The current operand reader prefers measure_kind over quantity_kind. A stale secondary alias is distinct from a wrong primary semantic reading.',
        'limits': ['Controlled explicit alias inputs; this report records actual standard-command and canonical outputs.',
            'No accepted scientific qualification was requested or inferred from caller summaries.']}
    return formula_report, quantity_report


if __name__ == '__main__':
    formula, quantity = run()
    for name, report in (('named-formula.json', formula), ('quantity-propagation.json', quantity)):
        (WORK / 'evidence/final' / name).write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'formula_status': formula['status'], 'checks': formula['checks'],
        'quantity_status': quantity['status'], 'quantity_observations': quantity['observations']}))
    raise SystemExit(formula['status'] != 'passed')

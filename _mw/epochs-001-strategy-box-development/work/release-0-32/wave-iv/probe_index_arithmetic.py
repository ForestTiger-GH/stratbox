"""Execute exact standard index arithmetic without inventing source authority.

The fixture's complete summary and labels are caller supplied. A successful
accepted arithmetic value must remain distinct from an accepted scientific
qualification. This probe makes no publisher, aggregation or performance claim.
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
from stratbox.sdk import StrategyBox
from stratbox.shared.build import implementation_identity
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.qualifications import ScopeRef, assess_applicability, operand_semantics


def row(value, *, kind='index'):
    return {'metric': 'fixture.retail.volume.index', 'measure_kind': kind,
        'unit': 'percent', 'scale': Decimal(1), 'period_kind': 'interval',
        'period': '2026-02', 'frequency': 'monthly', 'subject_namespace': 'economy',
        'subject': 'RU', 'dimensions': {}, 'perimeter': 'all',
        'definition_identity': 'fixture.index.base100',
        'methodology_identity': 'fixture.monthly.index',
        'reference_identity': 'fixture.geography2026', 'value_status': 'reported',
        'value': Decimal(value)}


def reference_fields(reference):
    return {name: getattr(reference, name) for name in ('stream_id', 'accepted_value_id', 'value_identity')}


def run():
    frozen = json.loads((WORK / 'evidence/final/source-freeze.json').read_text())
    before = source_digest(ROOT)
    script_before = sha256(Path(__file__).read_bytes()).hexdigest()
    build = implementation_identity()
    if before != frozen['source_sha256']:
        raise ValueError('The selected source differs from the final freeze.')
    checks, details = {}, {}
    with StrategyBox() as box:
        with localcontext() as caller_context:
            caller_context.prec = 3
            for label, amount, expected in (
                ('ordinary_exact', '105.2500', '5.2500'),
                ('long_decimal_exact', '105.0000000000000000000000000000000001',
                    '5.0000000000000000000000000000000001'),
            ):
                observed = row(amount)
                applicability = assess_applicability('index', (operand_semantics(observed),))
                checks[label + '_actual_operand_applicability'] = applicability.outcome == 'pass'
                dataset = SourceDataset('fixture.index', (observed,),
                    assessment=Assessment('complete', qualifications={'scientific', 'validated'}))
                with box.invoke('command.calculate.index', inputs={'observations': dataset}) as result:
                    success = result.outcome == 'succeeded'
                    checks[label + '_standard_sdk_succeeded'] = success
                    current = {'outcome': result.outcome, 'diagnostic_codes': list(result.diagnostic_codes)}
                    if success:
                        output = result.output('dataset')
                        value = output.rows[0]['value']
                        reference = result.accepted_use('dataset')
                        accepted = box.evidence.accepted(reference)
                        claims = box.evidence.qualifications(reference)
                        decision = box.evidence.currentness(CurrentnessRequest(reference,
                            ScopeRef('source', 'fixture.index'), box.evidence.knowledge_cut(),
                            datetime.now(timezone.utc)))
                        checks[label + '_exact_decimal'] = value == Decimal(expected)
                        checks[label + '_rate_quantity_percent_unit'] = (
                            output.rows[0]['measure_kind'] == 'rate'
                            and operand_semantics(output.rows[0]).quantity_kind == 'rate'
                            and output.rows[0]['unit'] == 'percent' and output.rows[0]['scale'] == 1)
                        checks[label + '_canonical_occurrence_and_body'] = (
                            accepted['accepted_use_ref'] == reference
                            and box.evidence.value(reference) == output)
                        checks[label + '_caller_summary_grants_no_scientific_claim'] = not claims.claims
                        checks[label + '_unproved_currentness_remains_unknown'] = decision.status == 'unknown'
                        current.update(expected_decimal=expected, actual_decimal=str(value),
                            measure_kind=output.rows[0]['measure_kind'], unit=output.rows[0]['unit'],
                            scale=str(output.rows[0]['scale']),
                            accepted_use=reference_fields(reference), accepted_claims=len(claims.claims),
                            currentness=decision.status, currentness_reasons=list(decision.reasons))
                    details[label] = current
            wrong = SourceDataset('fixture.index', (row('105.25', kind='stock'),),
                assessment=Assessment('complete'))
            with box.invoke('command.calculate.index', inputs={'observations': wrong}) as result:
                checks['wrong_quantity_kind_refused'] = (
                    result.outcome == 'failed' and 'calculation.index_required' in result.diagnostic_codes
                    and not result.outputs and not any(result.accepted_uses.values()))
                details['wrong_quantity_kind'] = {'outcome': result.outcome,
                    'diagnostic_codes': list(result.diagnostic_codes)}
        # Generic aggregation requires independent disjointness/coverage proof.
        # This negative result is deliberately not a positive aggregation claim.
        aggregation = assess_applicability('aggregate',
            (operand_semantics(row('105.25')), operand_semantics(row('105.25'))))
        checks['generic_aggregation_not_promoted_without_disjoint_proof'] = aggregation.outcome == 'unknown'
        details['generic_aggregation'] = {'outcome': aggregation.outcome,
            'finding_codes': [finding.code for finding in aggregation.findings]}
    after = source_digest(ROOT)
    checks['source_unchanged'] = after == before
    checks['harness_unchanged'] = sha256(Path(__file__).read_bytes()).hexdigest() == script_before
    return {'schema': 'stratbox.wave-iv-index-arithmetic-probe/1',
        'status': 'passed' if all(checks.values()) else 'failed',
        'source_sha256': before, 'source_after_sha256': after,
        'build_identity': build, 'script_sha256': script_before,
        'python': platform.python_version(), 'checks': checks, 'observations': details,
        'limits': ['Controlled base100 index arithmetic on actual standard SDK commands, exact accepted occurrences and canonical reread.',
            'The caller complete summary and labels establish no accepted source validity or currentness.',
            'The percent unit and unit scale are the explicit fixture scope; no arbitrary unit transformation is claimed.',
            'Generic aggregate applicability remains unknown without independent disjointness/coverage proof.',
            'This probe establishes neither a timing distribution nor historical publisher science.']}


if __name__ == '__main__':
    report = run()
    output = WORK / 'evidence/final/index-arithmetic.json'
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'status': report['status'], 'checks': report['checks']}))
    raise SystemExit(report['status'] != 'passed')

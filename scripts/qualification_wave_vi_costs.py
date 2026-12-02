"""Preserve every inherited cost coordinate without silently accepting it.

A current speedup qualifies its measured slice. It cannot retroactively close
an independently measured earlier latency or allocation regression. This report
keeps original IDs and JSON pointers addressable until a comparable capture or
an explicit, scoped owner decision supplies the missing evidence.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

if __package__:
    from .qualification_inventory import source_digest
else:
    from qualification_inventory import source_digest


CARRIED_GATES = {
    'PL-Q70': ('open_external_input', 'A positive managed SORS edition needs complete competent publisher acquisition and exact readback.'),
    'PL-Q72': ('open_external_input', 'Seven real SORS cases and original large publisher archives remain distinct from cost decisions.'),
    'PL-B01': ('open_cost', 'Small-route paired costs and the one-shot ledger-size coordinate require explicit comparable dispositions.'),
    'PL-B02': ('open_cost', 'W02/W03 and inherited Wave IV costs retain their original comparison scope.'),
    'PL-B04': ('open_measurement', 'Positive 1,000/4,000-use final-source routes require canonical/projection cardinalities and resource peaks.'),
    'PL-B06': ('open_measurement', '1,000-edition history, maintenance and recovery need exact independently stated workload scopes.'),
    'PL-B08': ('open_measurement', 'Encoding, fingerprint and repeated-read counts require exact payload attribution and repeat evidence.'),
    'PL-B15': ('open_external_input', 'Original real workload native captures cannot be replaced by synthetic shape measurements.'),
    'PL12': ('open_rollup', 'Adoption inherits the unresolved scientific and operational children.'),
    'PL13': ('open_rollup', 'Final qualification inherits science, cost and scale outcomes without optimistic promotion.'),
}


def report(repository):
    before = source_digest(repository)
    base = repository / '_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification'
    review_path, product_path = base / 'cost-review.json', base / 'product-core.json'
    review, product = json.loads(review_path.read_text()), json.loads(product_path.read_text())
    rows = []
    for key in review['inherited_open_flag_ids']:
        rows.append({'coordinate_id': key, 'origin': 'Wave IV inherited comparison',
            'disposition': 'open', 'reason': 'Historical paired latency/allocation evidence requires its own comparable rerun or scoped owner decision.',
            'required_evidence': 'Original harness, input size, instrumented mode and admitted obligation scope.'})
    for key in review['new_open_flag_ids']:
        _, case, metric = key.split(':', 2)
        rows.append({'coordinate_id': key, 'case': case, 'metric': metric,
            'disposition': 'open', 'causal_group': 'canonical_schema_floor',
            'reason': 'Overlapping physical/logical schema-floor observations remain separately addressable; an optimization on another workload does not settle them.',
            'required_evidence': 'Original W01/W02/W03 paired storage capture and an explicit schema-cost decision.'})
    observation = product['open_cost_flags'][0]
    rows.append({'source': product_path.relative_to(repository).as_posix(),
        'json_pointer': '/open_cost_flags/0', 'case': observation['case'], 'metric': observation['metric'],
        'disposition': 'open', 'causal_group': 'canonical_schema_floor',
        'original_absolute_delta': observation['absolute_delta'],
        'original_relative_delta': observation['relative_delta'],
        'reason': 'The one-shot ledger-size delta is preserved independently of the 32 named flags.',
        'required_evidence': 'Comparable one-shot five-sample size capture or explicit scoped owner acceptance.'})
    if len(rows) != 33 or len({row.get('coordinate_id') for row in rows if 'coordinate_id' in row}) != 32:
        raise ValueError('The expected 33 original cost coordinates changed; review the explicit input scope.')
    policy_path = repository / '_mw/epochs-001-strategy-box-development/work/release-0-34/wave-vi/performance/cost-decisions.json'
    applied_decisions = []
    if policy_path.is_file():
        policy = json.loads(policy_path.read_text())
        if policy.get('schema') != 'stratbox.wave-vi-engineering-cost-decisions/1':
            raise ValueError('Unknown cost-decision schema.')
        for item in policy['native_evidence']:
            evidence = repository / item['path']
            if sha256(evidence.read_bytes()).hexdigest() != item['sha256']:
                raise ValueError('A scoped cost decision no longer matches its exact native evidence.')
        named = {row['coordinate_id']: row for row in rows if 'coordinate_id' in row}
        seen = set()
        for decision in policy['decisions']:
            if decision['disposition'] != 'accepted_scoped':
                raise ValueError('The engineering policy contains an unknown disposition.')
            selected = []
            for identity in decision['coordinate_ids']:
                if identity in seen or identity not in named:
                    raise ValueError('Duplicate or foreign cost coordinate in the decision policy.')
                seen.add(identity)
                selected.append(named[identity])
            extra = decision.get('additional_coordinate')
            if extra is not None:
                matched = [row for row in rows if row.get('source') == extra['source']
                    and row.get('json_pointer') == extra['json_pointer']]
                if len(matched) != 1 or 'additional' in seen:
                    raise ValueError('The separately addressed one-shot coordinate is ambiguous.')
                seen.add('additional')
                selected.extend(matched)
            for row in selected:
                row.update(disposition='accepted_scoped', decision_id=decision['decision_id'],
                    reason=decision['reason'], accepted_scope=decision['scope'],
                    acceptance_limits=decision['limitations'], reopen_condition=decision['reopen_condition'],
                    accepted_historical_cost_is_current_performance_claim=False)
            applied_decisions.append(decision['decision_id'])
        if len(seen) != 33:
            raise ValueError('The engineering policy must preserve and address all 33 coordinates.')
    trace_path = base / 'traceability.json'
    trace = json.loads(trace_path.read_text())
    original = {row['id']: (index, row) for index, row in enumerate(trace['requirements'])}
    gates = []
    for identifier, (disposition, obligation) in CARRIED_GATES.items():
        index, historical = original[identifier]
        gates.append({'requirement_id': identifier, 'disposition': disposition,
            'completion_obligation': obligation, 'historical_status': historical['status'],
            'historical_evidence': {'path': trace_path.relative_to(repository).as_posix(),
                'json_pointer': f'/requirements/{index}',
                'sha256': sha256(trace_path.read_bytes()).hexdigest()},
            'historical_evidence_is_current_completion': False,
            'current_completion_evidence': [],
            'limitations': ['Native final-source operational evidence is accounted separately; this row preserves the carried gate.']})
        if applied_decisions and identifier in {'PL-B01', 'PL-B02', 'PL-Q72', 'PL13'}:
            gates[-1]['historical_cost_decision_status'] = 'accepted_scoped'
            gates[-1]['cost_decisions'] = applied_decisions
            if identifier in {'PL-B01', 'PL-B02'}:
                gates[-1]['disposition'] = 'open_current_comparable_measurement'
    if len(gates) != 10 or len({row['requirement_id'] for row in gates}) != 10:
        raise ValueError('The ten carried qualification gate IDs changed.')
    after = source_digest(repository)
    return {'schema': 'stratbox.wave-vi-cost-dispositions/1', 'status': 'incomplete',
        'accounting_status': 'passed' if before == after else 'source_changed',
        'source_sha256': before, 'source_after_sha256': after, 'source_unchanged': before == after,
        'addressed_coordinates': len(rows), 'dispositions': dict(Counter(row['disposition'] for row in rows)),
        'addressed_carried_gates': len(gates), 'carried_gates': gates,
        'carried_gate_dispositions': dict(Counter(row['disposition'] for row in gates)),
        'owner_cost_acceptance_inferred': False,
        'applied_engineering_cost_decisions': applied_decisions,
        'closed_historical_cost_coordinates': sum(row['disposition'] == 'accepted_scoped' for row in rows),
        'inputs': [{'path': path.relative_to(repository).as_posix(),
            'sha256': sha256(path.read_bytes()).hexdigest()} for path in
            ((review_path, product_path, trace_path, policy_path) if policy_path.is_file() else (review_path, product_path, trace_path))],
        'coordinates': rows}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    value = report(args.repository.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: value[key] for key in ('status', 'addressed_coordinates', 'dispositions')}))


if __name__ == '__main__':
    main()

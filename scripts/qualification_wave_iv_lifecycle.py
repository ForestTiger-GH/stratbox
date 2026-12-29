"""Finite offline lifecycle scale qualification on actual standard execution.

New Wave IV feature timings are unpaired, one-iteration measurements. Count
shapes are synthetic; historical corporate, escrow and DBF archives are absent.
Each case is independently rerunnable so process peak RSS has a clear boundary.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import platform
import resource
import sys
import tempfile
from threading import Lock
from time import perf_counter, sleep

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / 'src'))


def source_identity():
    digest = sha256()
    paths = sorted((REPOSITORY / 'src').rglob('*.py'))
    paths += [Path(__file__), REPOSITORY / 'scripts/qualification_wave_iii_structures.py']
    for path in paths:
        digest.update(str(path.relative_to(REPOSITORY)).encode())
        digest.update(b'\0')
        digest.update(path.read_bytes())
    return digest.hexdigest()


def required(result, output):
    assert result.outcome == 'succeeded', result.diagnostics
    return result.output(output)


def summarize_journal(store):
    from stratbox.core.storage.evidence.fact_stream import _record_bytes
    from stratbox.shared.data.processing.basis import BasisManifest
    counts, records, uses, largest, after = Counter(), 0, 0, 0, 0
    largest_acceptance = 0
    while True:
        page = store.journal.read_page(after=after, limit=1000)
        for fact in page.facts:
            counts[fact.kind] += 1
            size = len(_record_bytes(fact))
            largest = max(largest, size)
            if fact.kind == 'acceptance.committed':
                largest_acceptance = max(largest_acceptance, size)
                for record in store.evidence.acceptance_records(fact):
                    if record.get('forwarded'):
                        continue
                    manifest = BasisManifest(record.get('basis_uses', ()), record.get('basis_build_identity'))
                    assert isinstance(manifest, BasisManifest)
                    assert any(use.kind == 'method' for use in manifest.uses)
                    assert record.get('basis_cut') is not None
                    records += 1
                    uses += len(manifest.uses)
        after = page.scanned_through
        if not page.has_more:
            break
    assert largest <= 4096, (largest, counts)
    store.validate_integrity()
    return {'event_kinds': dict(counts), 'largest_fact_bytes': largest,
        'largest_acceptance_fact_bytes': largest_acceptance,
        'basis_records_checked': records, 'actual_basis_uses': uses, 'canonical': store.usage()}


def structures(family, members):
    from qualification_wave_iii_structures import qualify
    return qualify(family, members, lifecycle=True)['case']


class HTTP:
    """Count actual standard acquisition calls and simultaneous provider work."""
    def __init__(self):
        self.calls, self.active, self.peak = [], 0, 0
        self.lock = Lock()

    def exchange(self, request):
        from stratbox.core.network.contracts import HttpResponse
        with self.lock:
            self.active += 1
            self.peak = max(self.peak, self.active)
            self.calls.append(request.url)
        try:
            sleep(.001)
            return HttpResponse(200, request.url.encode(), {}, datetime.now(timezone.utc), 'https://publisher.example')
        finally:
            with self.lock:
                self.active -= 1


def mixed_refresh(issues):
    from stratbox.core.execution.contracts import ExecutionSettings
    from stratbox.sdk.profile import LocalProfile
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.materials.acquisition import RequestSpec
    from stratbox.shared.data.processing import (ProcessingAssessment, ProcessingDecision,
        ProcessingGoal, ProcessingRequirement, SourceStateKey, StateProjectionCheckpoint)

    source = 'fixture.finite_refresh'
    unchanged = issues // 2
    changed = (issues - unchanged) // 2
    seeded = unchanged + changed
    requests = [RequestSpec(f'https://publisher.example/issue-{index}/v1', source_id=source,
        metadata={'issue_id': str(index), 'asset_id': 'main'}) for index in range(issues)]
    desired = [RequestSpec(f'https://publisher.example/issue-{index}/v2', source_id=source,
        metadata={'issue_id': str(index), 'asset_id': 'main', 'revision': 'v2'})
        if unchanged <= index < seeded else requests[index] for index in range(issues)]
    http = HTTP()
    settings = ExecutionSettings(event_capacity=100000, max_accepted_values=10000,
        max_retained_bytes=512*1024**2, max_plan_bytes=256*1024**2,
        max_admitted_plan_bytes=512*1024**2, run_limits={'seconds': 3600})
    stages = {}
    with tempfile.TemporaryDirectory(prefix='stratbox-wave-iv-refresh-') as directory:
        root = Path(directory)
        with LocalProfile(root/'state', artifact_root=root/'files', settings=settings,
                providers={'http':http}) as profile:
            box = profile.box
            started = perf_counter()
            for offset in range(0, seeded, 100):
                chunk = requests[offset:min(offset+100, seeded)]
                decisions = tuple(ProcessingDecision(SourceStateKey(source, str(offset+i), 'main'),
                    'raw', 'acquire', ('missing',), action_id='command.material.fetch') for i in range(len(chunk)))
                assessment = ProcessingAssessment('seed', datetime.now(timezone.utc), decisions,
                    StateProjectionCheckpoint(profile.journal.stream_id, 0))
                plan = box.prepare_processing(assessment, {i:{'inputs':{'request':request},
                    'result_port':'material'} for i,request in enumerate(chunk)})
                result = box.run(plan)
                materials = required(result, 'results')
                retention_decisions = tuple(ProcessingDecision(SourceStateKey(source, str(offset+i), 'main'),
                    'retained', 'retain', ('retention_requested',), action_id='command.artifact.commit')
                    for i in range(len(chunk)))
                retention = ProcessingAssessment('seed-retention', datetime.now(timezone.utc), retention_decisions,
                    StateProjectionCheckpoint(profile.journal.stream_id, 0))
                retained = box.run(box.prepare_processing(retention, {i:{'inputs':{'material':material,
                    'destination':'originals'},'result_port':'reference'} for i,material in enumerate(materials)}))
                required(retained, 'results')
                retained.close()
                result.close()
            stages['seed_seconds'] = perf_counter()-started
            assert len(http.calls) == seeded
            started = perf_counter()
            box.state.advance(max_pages=100)
            stages['projection_seconds'] = perf_counter()-started
            snapshot = box.state.read((source,), view='history', limit=10000, max_bytes=32*1024**2)
            before = len(http.calls)
            raw = {value.accepted_value_id:value for value in snapshot.results if value.stage == 'raw'}
            prior_basis = {link.key.issue_id:raw[link.accepted_value_id].basis_identity
                for link in snapshot.matching_links if link.accepted_value_id in raw}
            decisions_count, reused, work, output_count = 0, 0, 0, 0
            started = perf_counter()
            for offset in range(0, issues, 100):
                chunk = desired[offset:offset+100]
                requirements = tuple(ProcessingRequirement('raw',
                    prior_basis[str(offset+i)] if offset+i < unchanged else
                        fingerprint(box.processing_basis('command.material.fetch', inputs={'request':request})),
                    persistent=False, currentness='not_required', output_name='material',
                    source_key=SourceStateKey(source, str(offset+i), 'main'),
                    allowed_actions=('command.material.fetch',)) for i,request in enumerate(chunk))
                goal = ProcessingGoal(SourceStateKey(source), requirements)
                assessment = required(box.assess_processing(goal, state=snapshot,
                    evaluation_time=datetime.now(timezone.utc), max_bytes=32*1024**2), 'assessment')
                counts = Counter(decision.action for decision in assessment.decisions)
                reused += counts['reuse']
                work += counts['acquire']
                decisions_count += len(assessment.decisions)
                assert set(counts) <= {'reuse', 'acquire'}, counts
                bound = {i:{'inputs':{'request':chunk[i]}, 'result_port':'material'}
                    for i,decision in enumerate(assessment.decisions) if decision.action != 'reuse'}
                result = box.run(box.prepare_processing(assessment, bound))
                outputs = required(result, 'results')
                assert len(outputs) == len(chunk)
                output_count += len(outputs)
                result.close()
            stages['assess_prepare_refresh_seconds'] = perf_counter()-started
            assert reused == unchanged and work == issues-unchanged, (reused,work,unchanged,[(d.action,d.reasons) for d in assessment.decisions])
            assert len(http.calls)-before == issues-unchanged
            actual_refresh = Counter(http.calls[before:])
            assert actual_refresh == Counter(request.url for request in desired[unchanged:])
            assert 1 <= http.peak <= settings.capacities['network']
            summary = summarize_journal(profile.box.session.store)
            return dict(status='passed', issues=issues, unchanged=unchanged, changed=changed,
                missing=issues-seeded, seeded_fetches=seeded, refresh_fetches=len(http.calls)-before,
                unchanged_fetches=0, decode_calls=0, decisions=decisions_count, outputs=output_count,
                reused=reused, work=work, peak_network_calls=http.peak,
                network_capacity=settings.capacities['network'], stage_seconds=stages, **summary)


def kep2(rows_count):
    from openpyxl import load_workbook
    from stratbox.actions.model.targets import ProductTarget
    from stratbox.core.execution.contracts import ExecutionSettings
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.core.storage.filestore import LocalFileStore
    from stratbox.domains.russia.rosstat.common.kep2 import KEP2_INDICATORS, KEP2_MEASURES
    from stratbox.sdk import StrategyBox
    from stratbox.shared.data.assessment import Assessment
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.expectations import ExpectationSet
    from stratbox.shared.data.selection import ObservationQuery, observation_member_key
    from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
    from stratbox.shared.errors import StratboxValueError

    source = 'rosstat.short_term_indicators'
    grain = ('indicator_id','measure','period')
    cells = tuple((indicator.id, measure[0]) for indicator in KEP2_INDICATORS for measure in KEP2_MEASURES)
    rows = []
    for ordinal in range(rows_count):
        indicator, measure = cells[ordinal % len(cells)]
        month = ordinal // len(cells)
        year, month_number = 1900+month//12, 1+month%12
        start = date(year, month_number, 1)
        display = date(year+1, 1, 1) if month_number == 12 else date(year, month_number+1, 1)
        end = display-timedelta(days=1)
        rows.append({'subject_namespace':'iso3166-1', 'subject':'RU', 'indicator_id':indicator,
            'measure':measure, 'metric':indicator+'.'+measure, 'unit':'RUB', 'scale':Decimal(1),
            'measure_kind':'flow', 'perimeter':'national', 'period_kind':'interval',
            'frequency':'monthly', 'period':(start.isoformat(),end.isoformat()),
            'period_start':start, 'period_end':end, 'display_date':display,
            'value':Decimal(ordinal)/10, 'value_status':'reported', 'raw_token':str(ordinal/10),
            'unit_literal':'synthetic', 'footnotes':(), 'number_format':'0.0', 'evidence_ref':f'fixture!{ordinal}'})
    dataset = SourceDataset(source, tuple(rows), issue_id='synthetic-scale', assessment=Assessment('complete'),
        source_uses=(SourceUse(SourceCoordinate(source_id=source, issue_id='synthetic-scale'), qualification='caller_reviewed_exact_original', evidence_ref='synthetic.scale.body'),))
    expectation = ExpectationSet(source, 'independent.synthetic.kep2.cells',
        tuple(observation_member_key(row, source, grain) for row in rows), closed=True)
    query = ObservationQuery(expectation=expectation, expectation_grain=grain)
    settings = ExecutionSettings(max_retained_bytes=1024**3, event_capacity=100000,
        max_accepted_values=10000, max_plan_bytes=256*1024**2,
        max_admitted_plan_bytes=512*1024**2, run_limits={'seconds':3600})
    evidence_store = StateEvidenceStore.memory(capacity=100000, max_record_bytes=16384,
        max_bytes=128*1024**2, max_objects_bytes=1024**3, max_objects=200000)
    stage = {}
    with tempfile.TemporaryDirectory(prefix='stratbox-wave-iv-kep2-') as directory:
        store = LocalFileStore(directory)
        with evidence_store, StrategyBox(store=evidence_store, providers={'filestore':store}, settings=settings) as box:
            started = perf_counter()
            selected_result = box.invoke('command.observations.select', inputs={'dataset':dataset,'query':query})
            selected = required(selected_result,'dataset')
            stage['selection_coverage_seconds'] = perf_counter()-started
            reference = selected_result.accepted_use('dataset')
            claims = box.evidence.qualifications(reference, limit=100, max_bytes=64*1024**2).claims
            coverage_claim, = (claim for claim in claims if claim.kind == 'expected_coverage')
            proof = box.evidence.proof(coverage_claim.proof_ref, max_bytes=128*1024**2)
            assert proof['evaluation'].status == 'complete' and len(proof['actual']) == rows_count
            assert proof['expectation'] == expectation
            assert coverage_claim.basis_identity == proof['basis'].identity
            assert not any(claim.kind == 'valid_observations' for claim in claims)
            started = perf_counter()
            target = ProductTarget('rosstat.kep2.monthly')
            view_result = box.invoke('command.view.prepare', target=target, inputs={'dataset':selected})
            view = required(view_result,'view')
            stage['view_seconds'] = perf_counter()-started
            assert len(view.value.rows) == rows_count
            started = perf_counter()
            product_result = box.invoke('command.product.render', target=target, inputs={'view':view}, parameters={'format':'xlsx'})
            product = required(product_result,'product')
            stage['xlsx_seconds'] = perf_counter()-started
            started = perf_counter()
            retained = box.invoke('command.artifact.commit', inputs={'material':product,'destination':'products'})
            material_ref = required(retained,'reference')
            stage['retain_seconds'] = perf_counter()-started
            assert material_ref.identity == product.identity
            assert all(effect.status == 'confirmed' for effect in retained.effects.values())
            book = load_workbook(BytesIO(product.data), read_only=True, data_only=True)
            try:
                evidence_count = sum(1 for _ in book['Evidence'].iter_rows())-1
                assert evidence_count == rows_count
            finally:
                book.close()
            summary = summarize_journal(evidence_store)
            large_proof_kind = coverage_claim.proof_ref.kind
            expected_identity = product.identity.sha256
            encoded_size = len(product.data)
            # Refuse the mandatory settlement fact after the actual external write.
            fault_store = StateEvidenceStore.memory()
            failures = 0
            append = fault_store._backend.append

            def refuse_settlement(**fact):
                nonlocal failures
                if fact['kind'] == 'effect.settled':
                    failures += 1
                    raise StratboxValueError('journal.record_limit', context={'actual_bytes': 2048, 'limit_bytes': 1024})
                return append(**fact)

            fault_store._backend.append = refuse_settlement
            started = perf_counter()
            with fault_store, StrategyBox(store=fault_store, providers={'filestore':store}, settings=settings) as fault_box:
                failed = fault_box.invoke('command.artifact.commit', inputs={'material':product,'destination':'faulted'})
                assert failed.outcome == 'failed' and not failed.outputs
                assert failed.effects and all(effect.status == 'confirmed' for effect in failed.effects.values())
                for effect in failed.effects.values():
                    assert effect.value.identity == product.identity
                    with store.open_read(effect.value.location) as body:
                        assert sha256(body.read()).hexdigest() == product.identity.sha256
                diagnostic = next(item for item in failed.diagnostics if item.code == 'journal.publication_failed')
                assert diagnostic.context['effect_status'] == 'confirmed'
                assert 'journal.record_limit' in failed.diagnostic_codes
                assert failures == 1
                failed.close()
            stage['faulted_retain_seconds'] = perf_counter()-started
            for result in (selected_result, view_result, product_result, retained):
                result.close()
            return dict(status='passed', rows=rows_count, xlsx_evidence_rows=evidence_count,
                xlsx_bytes=encoded_size, product_sha256=expected_identity,
                expected_members=rows_count, proof_kind=large_proof_kind,
                coverage_status='complete', scientific_validity='unqualified synthetic body',
                fault_effect_status='confirmed', fault_public_outputs=0, fault_injections=1,
                stage_seconds=stage, **summary)


def main():
    from stratbox import __version__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', choices=('structures','mixed-refresh','kep2'), required=True)
    parser.add_argument('--family', choices=('map','repeat','dispatch','collect'), default='map')
    parser.add_argument('--members', type=int, default=10000)
    parser.add_argument('--issues', type=int, default=197)
    parser.add_argument('--rows', type=int, default=15000)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.members <= 10000 or not 4 <= args.issues <= 1000 or not 1 <= args.rows <= 15000:
        parser.error('members 1..10000, issues 4..1000 and rows 1..15000 required')
    started = perf_counter()
    identity = source_identity()
    print(json.dumps({'case':args.case,'phase':'starting','source_identity':identity}), flush=True)
    case = (structures(args.family,args.members) if args.case == 'structures' else
        mixed_refresh(args.issues) if args.case == 'mixed-refresh' else kep2(args.rows))
    final_identity = source_identity()
    unchanged = final_identity == identity
    report = {'schema':'stratbox.wave-iv-lifecycle-scale/1', 'version':__version__,
        'python':platform.python_version(), 'platform':platform.platform(), 'source_identity':identity,
        'source_identity_end':final_identity, 'source_unchanged':unchanged,
        'status':'passed' if unchanged else 'source_changed', 'assertions_passed':True,
        'iterations':1, 'comparison':'unpaired new feature; no baseline ratio',
        'elapsed_seconds':perf_counter()-started, 'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'case':case, 'limitations':['Synthetic offline finite fixtures; no historical archive certification.',
            'No remote workflows or live publisher exchanges.',
            'Injected journal publication refusal qualifies local effect certainty, not hardware power loss.']}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'case':args.case,'status':report['status'],'seconds':report['elapsed_seconds']}),flush=True)


if __name__ == '__main__':
    main()

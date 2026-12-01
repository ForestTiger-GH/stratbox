"""One canonical 4,000-use obligation refuses an undersized replay destination.

This is a structural atomicity probe, not a timing distribution or a publisher
science claim. A trusted synthetic writer creates actual canonical metadata;
the SourceUse coordinates are declared data and grant no scientific authority.
"""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import platform
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[5]
WORK=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]

from qualification_inventory import source_digest
from stratbox.core.observability.journal import MemoryJournal
from stratbox.core.storage.source_state import SQLiteSourceState
from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
from stratbox.shared.build import implementation_identity
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.source_context import SourceCoordinate,SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError


def reference(value):
    return {name:getattr(value,name) for name in ('stream_id','accepted_value_id','value_identity')}


def counts(state):
    tables=('result_index','source_links','source_coordinates','observations',
        'representation_index','current_pointers','projection_meta')
    return {table:state._db.execute('SELECT count(*) FROM '+table).fetchone()[0] for table in tables}


def journal_state(journal):
    checkpoint=journal.checkpoint()
    usage=journal.usage()
    return {'tail':checkpoint.tail,'retained_after':checkpoint.retained_after,
        'consumers':dict(checkpoint.consumers),'accepted_uses':usage['accepted_uses'],
        'pending_projection_records':usage['pending_projection_records'],
        'pending_projection_bytes':usage['pending_projection_bytes'],
        'projection_backlog':usage['projection_backlog'],
        'projection_charges':list(journal._db.execute('SELECT * FROM projection_charges ORDER BY sequence'))}


def run():
    frozen=json.loads((WORK/'evidence/final/source-freeze.json').read_text())
    before_source=source_digest(ROOT)
    assert before_source==frozen['source_sha256']
    script=sha256(Path(__file__).read_bytes()).hexdigest()
    checks={}
    with tempfile.TemporaryDirectory(prefix='stratbox-q35-projection-') as temporary:
        folder=Path(temporary)
        with MemoryJournal() as journal,SQLiteSourceState(folder/'ample.sqlite',max_records=50000) as ample:
            journal.bind_source_state(ample)
            uses=tuple(SourceUse(SourceCoordinate('fixture.projection.'+str(number)),
                'source','declared') for number in range(4000))
            body=('synthetic-declared-projection-links',uses)
            identity=fingerprint(body)
            payload=journal.prepare_value(body,lease_id='q35-4000')
            assert payload is not None
            fact=journal.commit_acceptance(commit_id='q35-4000',run_id='synthetic-projection-quota',records=({
                'accepted_value_id':'q35-4000','value_identity':identity,'value_payload_ref':payload,
                'value_kind':'builtins:tuple','producer_action_id':'command.fixture.projection-writer',
                'producer_authority':'none','data_stage':'raw','output_name':'material',
                'processing_basis':('fixture-inputs','fixture-method','fixture-build'),
                'source_uses':uses,'qualification_claims':()},))
            journal.release_prepared('q35-4000')
            accepted=AcceptedUseRef(journal.stream_id,'q35-4000',identity)
            charge=ample.projection_delta(fact,records=journal.acceptance_records(fact))
            assert charge['records']==12001
            limit=charge['records']-1
            canonical_before=journal_state(journal)
            checkpoint_before=journal.checkpoint()
            record_before=journal.accepted_summary(accepted)
            with SQLiteSourceState(folder/'limited.sqlite',max_records=limit) as limited:
                rows_before=counts(limited)
                capacity_before=limited.projection_capacity(journal.stream_id)
                usage_before=limited.storage_usage()
                failure=None
                try:
                    journal.bind_source_state(limited)
                except SourceStateCapacityExceeded as error:
                    failure={'type':type(error).__name__,'code':error.code,'dimension':error.dimension,
                        'context':dict(error.context)}
                assert failure is not None and failure['code']=='source_state.capacity_exhausted'
                assert failure['dimension']=='records' and failure['context']['limit']==limit
                rows_after=counts(limited)
                capacity_after=limited.projection_capacity(journal.stream_id)
                usage_after=limited.storage_usage()
                canonical_after=journal_state(journal)
                checks['actual_canonical_group_has_4000_declared_links']=len(
                    journal.accepted_record(accepted)['source_uses'])==4000
                checks['no_scientific_authority_minted']=not journal.qualifications(accepted).claims
                checks['record_ceiling_below_group_charge']=limit<charge['records']
                checks['typed_records_quota']=failure['dimension']=='records'
                checks['all_normalized_rows_rolled_back']=rows_before==rows_after and not any(rows_after.values())
                checks['logical_usage_rolled_back']=({key:value for key,value in usage_before.items() if key not in {'physical_bytes','free_pages'}}
                    =={key:value for key,value in usage_after.items() if key not in {'physical_bytes','free_pages'}})
                checks['checkpoint_cursor_absent']=limited.checkpoint(journal.stream_id) is None
                checks['projection_capacity_cut_unchanged']=capacity_before==capacity_after
                checks['canonical_tail_cursor_ack_and_obligation_unchanged']=canonical_before==canonical_after
                checks['canonical_checkpoint_unchanged']=journal.checkpoint()==checkpoint_before
                checks['consumer_ack_remains_zero']=canonical_after['consumers']['source-state']==0
                checks['canonical_projection_charge_retained']=(canonical_after['pending_projection_records']==charge['records']
                    and canonical_after['pending_projection_bytes']==charge['bytes'])
                checks['previous_bound_owner_restored']=journal.bound_source_state is ample
                checks['canonical_exact_body_and_record_retained']=(journal.value(accepted)==body
                    and journal.accepted_summary(accepted)==record_before)
                prune_code=None
                try:journal.prune(fact.sequence)
                except StratboxValueError as error:prune_code=error.code
                checks['unacknowledged_obligation_protects_pruning']=prune_code=='journal.consumer_lagging'
                assert journal.checkpoint()==checkpoint_before
                details={'accepted_use':reference(accepted),'fact_sequence':fact.sequence,
                    'canonical_accepted_count':fact.data['accepted_count'],'source_use_count':4000,
                    'estimated_group_charge':charge,'configured_max_records':limit,'failure':failure,
                    'rows_before':rows_before,'rows_after':rows_after,
                    'usage_before':usage_before,'usage_after':usage_after,
                    'capacity_before':capacity_before,'capacity_after':capacity_after,
                    'canonical_before':canonical_before,'canonical_after':canonical_after,
                    'prune_refusal':prune_code}
    after_source=source_digest(ROOT)
    checks['source_unchanged']=after_source==before_source
    checks['harness_unchanged']=sha256(Path(__file__).read_bytes()).hexdigest()==script
    assert all(checks.values()),checks
    return {'schema':'stratbox.wave-iv-projection-quota-probe/1','status':'passed',
        'source_sha256':before_source,'source_after_sha256':after_source,
        'script_sha256':script,'build_identity':implementation_identity(),'python':platform.python_version(),
        'measured_iterations':1,'development_harness_attempts':1,'timing_distribution':False,'checks':checks,'observations':details,
        'scope':'One actual 4,000-use canonical trusted-writer group, committed with adequate reserved projection capacity, '
            'then replayed into a below-charge SQLiteSourceState destination. Failed SQL rollback may retain physical WAL/free-page allocation; logical rows/counters/cursor/ACK are the atomicity contract. No publisher science or performance distribution.'}


if __name__=='__main__':
    report=run()
    output=WORK/'evidence/final/projection-quota-4000.json'
    with output.open('x') as stream:json.dump(report,stream,indent=2,sort_keys=True);stream.write('\n')
    print(json.dumps({'status':report['status'],'source_sha256':report['source_sha256'],
        'script_sha256':report['script_sha256'],'checks':report['checks']},sort_keys=True))

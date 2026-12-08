"""Journal refusal retains its actual cause and independent effect certainty."""
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.sqlite import SQLiteStateEvidence
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors import StratboxValueError
from stratbox.sdk import StrategyBox
import pytest


class RefusingJournal(SQLiteStateEvidence):
    def __init__(self,kind):
        super().__init__(None, capacity=10000, minimum_free_bytes=0)
        self.kind,self.failures=kind,0
    def append(self,**fact):
        if fact['kind']==self.kind:
            self.failures+=1
            raise StratboxValueError('journal.record_limit',context={'actual_bytes':2048,'limit_bytes':1024})
        return super().append(**fact)
    def commit_acceptance(self, **fact):
        if fact.get('kind', 'acceptance.committed') == self.kind:
            self.failures += 1
            raise StratboxValueError('journal.record_limit', context={'actual_bytes':2048,'limit_bytes':1024})
        return super().commit_acceptance(**fact)


def test_real_journal_limit_reports_the_exact_compact_event_size():
    journal = StateEvidenceStore.memory(max_record_bytes=64)
    with pytest.raises(StratboxValueError) as failure:
        journal.journal.append(kind='fixture.large',run_id='run',data={'value':'x'*128})
    assert failure.value.code=='journal.record_limit'
    assert failure.value.context['actual_bytes']>64
    assert failure.value.context['limit_bytes']==64
    assert failure.value.context['event_kind']=='fixture.large'
    with pytest.raises(StratboxValueError) as serialized:
        journal.journal.append(kind='fixture.small',run_id='run',data={})
    assert serialized.value.context['actual_bytes']>64
    assert 'observed_minimum_bytes' not in serialized.value.context


def test_journal_failure_preserves_primary_size_limit_in_emergency_diagnostics():
    journal=StateEvidenceStore(RefusingJournal('acceptance.committed'))
    with StrategyBox(store=journal) as box:
        with box.invoke('command.material.inspect',inputs={'material':Material(b'original')}) as result:
            assert result.outcome=='failed' and not result.outputs
            cause=next(item for item in result.diagnostics if item.code=='journal.record_limit')
            failure=next(item for item in result.diagnostics if item.code=='journal.publication_failed')
            assert failure.cause_refs==(cause.diagnostic_id,)
            assert cause.context=={'actual_bytes':2048,'limit_bytes':1024}
            assert failure.context['effect_status']=='none'
    assert journal._backend.failures==1


def test_journal_failure_does_not_replace_a_confirmed_external_effect_with_unknown(tmp_path):
    journal=StateEvidenceStore(RefusingJournal('effect.settled'))
    with StrategyBox(store=journal,providers={'filestore':LocalFileStore(str(tmp_path))}) as box:
        with box.invoke('command.artifact.commit',inputs={'material':Material(b'original'),'destination':'retained'}) as result:
            assert result.outcome=='failed' and not result.outputs
            assert result.effects and all(receipt.status=='confirmed' for receipt in result.effects.values())
            failure=next(item for item in result.diagnostics if item.code=='journal.publication_failed')
            assert failure.context['effect_status']=='confirmed'
            assert failure.cause_refs
    assert journal._backend.failures==1

"""Journal pages are portable pure records with immutable observation metadata."""
import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.portable import restore_tree, validate_portable_tree


def test_page_and_checkpoint_roundtrip_with_exact_content_identity():
    journal = StateEvidenceStore.memory()
    journal.journal.append(kind='fixture.observed', run_id='first', data={'details': {'count': [1, 2]}})
    journal.journal.append(kind='run.finished', run_id='other')
    for value in (journal.journal.read_page(), journal.journal.read_page(run_id='first'), journal.journal.checkpoint()):
        tree = validate_portable_tree(canonical_tree(value))
        restored = restore_tree(tree)
        assert type(restored) is type(value)
        assert fingerprint(restored) == fingerprint(value)
    page = restore_tree(canonical_tree(journal.journal.read_page()))
    with pytest.raises(TypeError):
        page.facts[0].data['details']['count'] = (3,)

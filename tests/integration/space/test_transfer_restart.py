"""Crash the sender after the recipient commits, before local settlement."""
from dataclasses import asdict
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.space.results import scratch
from stratbox.transfer import HandoffEvidence, TransferIntent, coverage_digest


class DurableRecipient:
    scope_id = 'verified-target'
    supported_levels = frozenset({'stored'})
    atomic_batch = False

    def __init__(self, path, *, crash=None):
        self.path, self.crash = path, crash
        self.writes, self.queries = [], []

    def precondition(self, target, member):
        return 'existing' if (self.path / member).exists() else 'absent'

    def send(self, intent, payload):
        assert intent.expected_token == 'absent'
        name, = payload.names
        assert name == intent.member
        path = self.path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as sink:
            for block in payload.chunks(name):
                sink.write(block)
        self.writes.append(intent.ordinal)
        with (self.path / intent.effect_id).open('x') as stream:
            json.dump(asdict(intent), stream)
        if intent.ordinal == self.crash:
            os._exit(47)
        return self.lookup(intent)

    def lookup(self, intent):
        self.queries.append(intent.ordinal)
        path = self.path / intent.effect_id
        if not path.exists():
            return None
        saved = TransferIntent(**json.loads(path.read_bytes()))
        body = (self.path / saved.member).read_bytes()
        observed = coverage_digest(((saved.member, sha256(body).hexdigest(), len(body)),))
        return HandoffEvidence(saved, saved.effect_id, 'stored', observed, len(body))


def _send_and_crash(base, mode):
    recipient = DurableRecipient(base / 'recipient', crash=1 if mode == 'set' else 0)
    with DataSpace.read_only(base / 'root') as space:
        operation = 'operation.delivery.' + ('zip' if mode == 'zip' else 'files')
        with space.offer('originals', operation=operation, scratch=base / 'scratch') as lease:
            plan = lease.plan_send(recipient, target='reports', level='stored',
                                   attempt_id='interrupted', journal=base / 'journal')
            lease.send(recipient, plan=plan, journal=base / 'journal')
    raise AssertionError('The child completed without a forced exit.')


@pytest.mark.parametrize('mode', ['one', 'set', 'zip'])
def test_recover_after_recipient_commit(tmp_path, mode, monkeypatch):
    root, journal = tmp_path / 'root', tmp_path / 'journal'
    (tmp_path / 'scratch').mkdir()
    with DataSpace.open(root, mode='offline') as writer:
        refs = [writer.capture('fns.sme', '2026-0' + month + '-10', month.encode(),
                               filename=month + '.json')[0] for month in ('1' if mode == 'one' else '123')]
    child = subprocess.run([sys.executable, __file__, str(tmp_path), mode], timeout=90,
                           env={**os.environ, 'PYTHONPATH': os.pathsep.join(sys.path)})
    assert child.returncode == 47
    # Change visible membership before recovery. The original source keys must win.
    with DataSpace.open(root, mode='offline') as writer:
        writer.capture('fns.sme', '2026-04-10', b'4', filename='later.json')
    recipient = DurableRecipient(tmp_path / 'recipient')
    with DataSpace.read_only(root) as space:
        with monkeypatch.context() as patch:
            patch.setattr(scratch, 'time', lambda: time.time() + 86400)
            assert space.clean_transfers(scratch=tmp_path / 'scratch') == 1
        assert not list((tmp_path / 'scratch').rglob('payload'))
        plan = space.transfer_plan(recipient, target='reports', journal=journal, attempt_id='interrupted')
        assert plan.compression == ('deflated' if mode == 'zip' else None)
        assert [row[0] for row in plan.members] == list(range(len(refs)))
        assert {row[1] for row in plan.members} == {ref.key for ref in refs}
        if mode != 'set':
            monkeypatch.setattr(space, 'offer', lambda *args, **kwargs: pytest.fail('Unexpected restaging.'))
        result = space.resume_transfer(recipient, plan=plan, journal=journal, scratch=tmp_path / 'scratch')
        assert result.status == 'confirmed' and result.confirmed == plan.names and not result.remaining
        assert result.confirmed_level == 'stored'
        assert recipient.queries[0] == (1 if mode == 'set' else 0)
        assert recipient.writes == ([2] if mode == 'set' else [])
        assert space.resume_transfer(recipient, journal=journal, plan=plan) == result
        assert recipient.writes == ([2] if mode == 'set' else [])
        assert all('later' not in name for name in result.confirmed)
    assert not list(root.rglob('*.zip'))
    assert not list(journal.rglob('*.zip'))
    assert not list((tmp_path / 'scratch').rglob('payload'))


if __name__ == '__main__':
    _send_and_crash(Path(sys.argv[1]), sys.argv[2])

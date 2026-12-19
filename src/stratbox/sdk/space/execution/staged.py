"""Private DBF staging. Publish neither member until Core confirms both writes."""
from __future__ import annotations

from contextlib import contextmanager, ExitStack
from contextvars import ContextVar
from tempfile import TemporaryDirectory

from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.sdk.space.session import current_run
from stratbox.shared.identity import ByteIdentity

_ACTIVE = ContextVar('stratbox_dbf_staging', default=None)


@contextmanager
def stage_conversions(space):
    """Own a lazy, isolated provider for all DBF members of one managed request."""
    active = _ACTIVE.get()
    if active is not None and active[0] is space:
        yield active[1]
        return
    with ExitStack() as stack:
        provider = []

        def acquire():
            if not provider:
                root = stack.enter_context(TemporaryDirectory(prefix='stratbox-dbf-'))
                store = LocalFileStore(root)
                run = current_run(space)
                factory = run.open_box if run is not None else space._new_box
                box = stack.enter_context(factory(extra_providers={'filestore': store}))
                provider.append((box, store))
            return provider[0]

        token = _ACTIVE.set((space, acquire))
        try:
            yield acquire
        finally:
            _ACTIVE.reset(token)


def _read(store, ref):
    with store.open_read(ref.location) as stream:
        body = stream.read(ref.identity.size + 1)
    if ByteIdentity.of(body) != ref.identity:
        raise ValueError('space.staged_member_changed')
    return body


def export_pair(space, material, policy):
    with stage_conversions(space) as staging:
        box, store = staging()
        result = invoke(box, 'operation.dbf.export_csv', {
            'material': material, 'policy': policy, 'destination': 'pair'}, placement='staged')
        refs = result['csv_reference'], result['evidence_reference']
        receipts = result['receipts']
        if (not result['physical_assessment'].complete or len(receipts) != 2
                or len({ref.effect_id for ref in refs}) != 2
                or any(item.status != 'confirmed' for item in receipts)
                or {item.effect_id for item in receipts} != {ref.effect_id for ref in refs}):
            raise ValueError('space.unconfirmed_dbf_pair')
        run = current_run(space)
        if run is not None:
            run.check_cancelled()
        return tuple(_read(store, ref) for ref in refs)

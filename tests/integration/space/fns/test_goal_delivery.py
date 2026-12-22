"""One membership proof can stage multiple independently consumed host offers."""
from io import BytesIO
import json
from zipfile import ZipFile

import pytest

from stratbox.sdk import DataSpace, Goal, Members, Ref, Request
from .fixtures import SME, SME_DAY
from .qualified_fixture import complete_sme


def test_temporary_files_and_zip_agree_and_expire(tmp_path):
    body = complete_sme()
    selection = Members(Ref('sme', 'material'))
    goals = (Goal('sme', result='originals', target=SME, issue=SME_DAY,
                  inputs={'material': body}),
             Goal('plain', action='operation.delivery.files', inputs={'selection': selection}),
             Goal('zip', action='operation.delivery.zip', inputs={'selection': selection}))
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(Request(goals)) as result:
            assert result.outcome == 'succeeded', result.coverage()
            assert result.manifest['work']['membership_decisions'] == 1
            files = result.goal('plain').output('offer')
            archive = result.goal('zip').output('offer')
            assert files.descriptor.selection_digest == archive.descriptor.selection_digest
            assert files.descriptor.offer_id != archive.descriptor.offer_id
            with ZipFile(BytesIO(b''.join(archive.chunks()))) as package:
                assert package.read(files.members[0]) == b''.join(files.chunks()) == body
            assert files.state == archive.state == 'consumed'
            frozen = space.freeze(result.selection(('sme', 'material')))
            assert not space.store.list()
        assert files.closed and archive.closed and not archive.path.exists()
        with pytest.raises(ValueError, match='expired_lease'):
            space.freeze(frozen)


def test_durable_selected_group_has_independently_verified_descriptor(tmp_path):
    goal = Goal('r', result='records', target=SME, issue=SME_DAY, profile='R3',
                inputs={'material': complete_sme()}, retain=('records',))
    with DataSpace.open(tmp_path, mode='offline') as space:
        with space.run(Request((goal,))) as result:
            assert result.outcome == 'succeeded', result.coverage()
            pin, = result.goal('r').output('group')
            selected = result.selection(('r', 'group'))
        with space.offer(selected) as files:
            table, companion = files.members
            assert companion == table + '.descriptor.json'
            assert b''.join(files.chunks(table)) == space.read(pin)
            metadata = json.loads(b''.join(files.chunks(companion)))
            assert metadata['identity'] == pin.metadata['group_identity']
            assert metadata['descriptor']['sha256'] == pin.sha256


def test_missing_group_blocks_delivery_without_poisoning_a_material(tmp_path):
    request = Request((
        Goal('ready', target=SME, issue=SME_DAY, result='originals', inputs={'material': complete_sme()}),
        Goal('missing', target=SME, issue=SME_DAY, result='records', retain=('records',)),
        Goal('package', action='operation.delivery.zip', inputs={
            'selection': Members(Ref('ready', 'material'), Ref('missing', 'group'))}),
    ))
    with DataSpace.open(tmp_path, mode='offline') as space, space.run(request) as result:
        assert result.goal('package').outcome == 'blocked'
        assert not result.goal('package').accepted('offer')
        assert result.goal('ready').output('material').data == complete_sme()
        assert result.manifest['work']['scratch_bytes'] == 0

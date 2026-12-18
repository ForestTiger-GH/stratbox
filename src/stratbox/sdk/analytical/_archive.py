"""Streaming retention and independent archive membership for notebook tasks."""
from __future__ import annotations

import json

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import ExpectationSet, MemberKey
from stratbox.shared.data.materials.carriers import Material

from stratbox.sdk.analytical.execution.measurements import phase


def json_material(value, name):
    body = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    return Material(body.encode('utf-8'), 'application/json', metadata={'filename': name})


def retain(context, material, directory, *, max_bytes=None):
    destination = context.relative(context.workspace / 'retained' / directory)
    with context.invoke('command.artifact.commit', inputs={
        'material': material,
        'destination': destination,
    }, parameters={} if max_bytes is None else {'max_bytes': max_bytes}) as saved:
        return saved.require().output('reference')


def archive(context, members, *, scope, expected_names, compression='deflated', max_bytes=16 * 1024**3,
            max_member_bytes=None, max_unpacked_bytes=None):
    expected_names = tuple(expected_names)
    expected = ExpectationSet(scope, fingerprint((scope, expected_names)), required=tuple(
        MemberKey('archive_member', scope, (('name', name),)) for name in expected_names
    ), closed=True)
    destination = context.relative(context.workspace / 'retained' / 'archives')
    with phase(context, 'rendering'), context.invoke('scenario.archive.originals', inputs={
        'members': tuple({'name': name, 'material': value} for name, value in members.items()),
        'expected': expected,
        'destination': destination,
    }, parameters={
        'placement': 'staged',
        'compression': compression,
        'max_bytes': max_bytes,
        'max_member_bytes': max_bytes if max_member_bytes is None else max_member_bytes,
        'max_unpacked_bytes': max_bytes if max_unpacked_bytes is None else max_unpacked_bytes,
        'max_members': max(1000, len(expected_names), len(members)),
    }) as saved:
        saved.require()
        return saved.output('reference'), saved.output('manifest'), saved.output('assessment')

"""Checkpoint materialization and suffix queries for the canonical ledger.

The physical owner holds both locks, pins the source read transaction and
commits the installation. These helpers never acquire another writer.
"""
from __future__ import annotations

import json
import os
import shutil
import sqlite3

from stratbox.core.storage.checkpoints import atomic_json
from stratbox.core.storage.evidence.objects import ImmutableObjects, sync_directory
from stratbox.core.storage.evidence.products import PRODUCT_TABLES
from stratbox.core.storage.schema import ensure_directory_schema
from stratbox.shared.errors import StratboxRuntimeError, StratboxValueError


def export_cut(owner, destination, *, max_bytes, max_files, max_file_bytes):
    """The target database is a detached copy, never a live writer."""
    roots = tuple(owner.objects.closure(owner._roots()))
    total, files = 0, 0
    def charge(size):
        nonlocal total, files
        total += size
        files += 1
        if (max_bytes is not None and total > max_bytes or max_files is not None and files > max_files
                or max_file_bytes is not None and size > max_file_bytes):
            raise StratboxValueError('journal.checkpoint_size_limit')
    try:
        ensure_directory_schema(destination,'journal')
        source_features = (json.loads((owner.directory/'schema.json').read_bytes()).get('features', ())
            if owner.directory is not None else ())
        if owner._shared_payload_feature or 'disjoint-mapping/1' in source_features:
            from stratbox.core.storage.schema import require_directory_feature
            require_directory_feature(destination, 'journal', 'disjoint-mapping/1')
        identity = destination/'stream-id'
        identity.write_text(owner.stream_id)
        codec_files=[]
        if owner._payload_codec_requirements:
            codec_path=destination/'payload-codecs.json'
            atomic_json(codec_path,{'schema':'stratbox.payload-codecs/1','codecs':owner._payload_codec_requirements})
            codec_files.append(codec_path)
        database_bytes = owner._db.execute('PRAGMA page_count').fetchone()[0] * owner._db.execute('PRAGMA page_size').fetchone()[0]
        overhead = (destination/'schema.json').stat().st_size + identity.stat().st_size + sum(path.stat().st_size for path in codec_files)
        if (max_file_bytes is not None and database_bytes > max_file_bytes
                or max_bytes is not None and database_bytes + overhead + sum(ref.size for ref in roots) > max_bytes
                or max_files is not None and len(roots) + 3 + len(codec_files) > max_files):
            raise StratboxValueError('journal.checkpoint_size_limit')
        database = sqlite3.connect(destination/'ledger.sqlite')
        try:
            def progress(status,remaining,total_pages):
                if max_file_bytes is not None and total_pages * owner._db.execute('PRAGMA page_size').fetchone()[0] > max_file_bytes:
                    raise StratboxValueError('journal.checkpoint_size_limit')
            owner._db.backup(database,pages=256,progress=progress)
            database.execute('PRAGMA journal_mode=DELETE')
        finally:
            database.close()
        for path in (destination/'schema.json',identity,destination/'ledger.sqlite',*codec_files):
            charge(path.stat().st_size)
            with path.open('rb') as stream:
                os.fsync(stream.fileno())
        objects = ImmutableObjects(destination/'objects',owner.stream_id,
            max_object_bytes=owner.objects.max_object_bytes,max_bytes=owner.objects.max_bytes,
            max_objects=owner.objects.max_objects)
        for ref in roots:
            charge(ref.size)
            objects.put_raw(ref,owner.objects._read(ref))
        sync_directory(destination)
    except BaseException:
        shutil.rmtree(destination,ignore_errors=True)
        raise
    return owner.recovery_metadata()


def suffix_relations():
    tables = ('accepted_uses', 'acceptance_groups', 'authority', 'edges', 'roots', 'facts', 'consumers', 'projection_charges', 'basis_uses', 'change_observations', 'publication_heads', 'publication_work', *PRODUCT_TABLES)
    return {table: 'recovery_suffix_' + table for table in tables}


def stage_suffix(owner, live, temporary, *, after, max_bytes, max_files, max_file_bytes):
    """Validate overlap before publishing any recovered ledger authority."""
    live.validate_integrity()
    if (live.stream_id != owner.stream_id or owner._tail != after
            or live._tail < after or live._floor > after
            or live._generation < owner._generation or live._cursor_key != owner._cursor_key):
        raise StratboxValueError('journal.stream_identity_conflict')
    # Temporary SQLite relations bound resident memory during exact
    # overlap checks and a large, independently owned suffix copy.
    for table in temporary:
        name = temporary[table]
        owner._db.execute('DROP TABLE IF EXISTS temp.' + name)
        owner._db.execute('CREATE TEMP TABLE ' + name + ' AS SELECT * FROM main.' + table + ' WHERE 0')
        columns = owner._db.execute('PRAGMA main.table_info(' + table + ')').fetchall()
        statement = 'INSERT INTO ' + name + ' VALUES(' + ','.join('?' for _ in columns) + ')'
        rows = live._db.execute('SELECT * FROM ' + table)
        while page := rows.fetchmany(256):
            owner._db.executemany(statement, page)
    for table, columns in (('accepted_uses', 'accepted_id'), ('acceptance_groups', 'commit_id'),
            ('facts', 'sequence'), ('consumers', 'name'), ('roots', 'owner_type,owner_id,digest'),
            ('product_editions','accepted_id'),('product_transitions','transition_id'),
            ('product_slots','slot_key'),('product_delivery_intents','delivery_id'),
            ('product_delivery_outcomes','delivery_id,identity')):
        owner._db.execute('CREATE UNIQUE INDEX temp.' + temporary[table] + '_identity ON ' +
            temporary[table] + '(' + columns + ')')
    for table, identity in (('accepted_uses', 'accepted_id'), ('acceptance_groups', 'commit_id')):
        name = temporary[table]
        columns = [row[1] for row in owner._db.execute('PRAGMA main.table_info(' + table + ')')]
        immutable_columns = [column for column in columns if column != 'retired']
        conflict = ' OR '.join('a."' + column + '" IS NOT b."' + column + '"' for column in immutable_columns)
        if (owner._db.execute('SELECT 1 FROM main.' + table + ' a LEFT JOIN ' + name + ' b ON a.' + identity + '=b.' + identity +
                ' WHERE b.' + identity + ' IS NULL OR (' + conflict + ') OR a.retired>b.retired LIMIT 1').fetchone()
                or owner._db.execute('SELECT 1 FROM ' + name + ' b LEFT JOIN main.' + table + ' a ON a.' + identity + '=b.' + identity +
                    ' WHERE b.retired NOT IN (0,1) OR (a.' + identity + ' IS NULL AND b.sequence<=?) LIMIT 1', (after,)).fetchone()):
            raise StratboxValueError('evidence.commit_conflict')
    for table,keys in (('product_editions',('accepted_id',)),('product_transitions',('transition_id',)),
            ('product_delivery_intents',('delivery_id',)),('product_delivery_outcomes',('delivery_id','identity'))):
        name=temporary[table]
        columns=[row[1] for row in owner._db.execute('PRAGMA main.table_info('+table+')')]
        match=' AND '.join('a."'+key+'"=b."'+key+'"' for key in keys)
        conflict=' OR '.join('a."'+column+'" IS NOT b."'+column+'"' for column in columns)
        if (owner._db.execute('SELECT 1 FROM main.'+table+' a LEFT JOIN '+name+' b ON '+match+
                ' WHERE b."'+keys[0]+'" IS NULL OR ('+conflict+') LIMIT 1').fetchone()
                or owner._db.execute('SELECT 1 FROM '+name+' b LEFT JOIN main.'+table+' a ON '+match+
                    ' WHERE a."'+keys[0]+'" IS NULL AND b.sequence<=? LIMIT 1',(after,)).fetchone()):
            raise StratboxValueError('evidence.commit_conflict')
    if owner._db.execute('''SELECT 1 FROM main.publication_work a
            LEFT JOIN recovery_suffix_publication_work b USING(feed)
            WHERE b.feed IS NULL OR b.sequence<a.sequence
            OR (b.sequence=a.sequence AND b.digest<>a.digest) LIMIT 1''').fetchone():
        raise StratboxValueError('evidence.commit_conflict')
    if owner._db.execute('''SELECT 1 FROM main.facts a LEFT JOIN recovery_suffix_facts b USING(sequence)
            WHERE a.sequence>? AND a.sequence<=? AND
            (b.sequence IS NULL OR a.payload IS NOT b.payload OR a.kind IS NOT b.kind OR a.run_id IS NOT b.run_id)
            LIMIT 1''', (live._floor, after)).fetchone():
        raise StratboxValueError('evidence.fact_conflict')
    if owner._db.execute('''SELECT 1 FROM main.consumers a JOIN recovery_suffix_consumers b USING(name)
            WHERE a.name<>'source-state' AND b.sequence<a.sequence LIMIT 1''').fetchone():
        raise StratboxValueError('journal.consumer_regression')
    if owner._db.execute('''SELECT 1 FROM main.roots a JOIN recovery_suffix_roots b
            ON a.owner_type=b.owner_type AND a.owner_id=b.owner_id AND a.digest=b.digest
            WHERE a.ref IS NOT b.ref LIMIT 1''').fetchone():
        raise StratboxValueError('evidence.object_corrupt')
    accepted_count = owner._db.execute('SELECT count(*) FROM recovery_suffix_accepted_uses').fetchone()[0]
    group_count = owner._db.execute('SELECT count(*) FROM recovery_suffix_acceptance_groups').fetchone()[0]
    authority_count = owner._db.execute('SELECT count(*) FROM recovery_suffix_authority').fetchone()[0]
    edge_count = owner._db.execute('SELECT count(*) FROM recovery_suffix_edges').fetchone()[0]
    fact_bytes = owner._bytes + owner._db.execute(
        'SELECT coalesce(sum(size),0) FROM recovery_suffix_facts WHERE sequence>?', (after,)).fetchone()[0]
    if (accepted_count > owner.max_accepted_uses or group_count > owner.max_acceptance_groups or edge_count > owner.max_edges
            or authority_count > owner.max_authority_rows
            or live._tail - owner._floor > owner.capacity or fact_bytes > owner.max_bytes):
        raise StratboxRuntimeError('evidence.capacity_exhausted')
    if any(owner._db.execute('SELECT count(*) FROM '+temporary[table]).fetchone()[0]>
            getattr(owner,'max_'+table) for table in PRODUCT_TABLES):
        raise StratboxRuntimeError('evidence.capacity_exhausted')
    refs = tuple(live.objects.closure(live._roots()))
    additions = tuple(ref for ref in refs if ref.digest not in owner.objects._sizes)
    object_bytes = owner.objects.bytes_used + sum(ref.size for ref in additions)
    object_count = len(owner.objects._sizes) + len(additions)
    page_size = owner._db.execute('PRAGMA main.page_size').fetchone()[0]
    initial_database_bytes = owner._db.execute('PRAGMA main.page_count').fetchone()[0] * page_size
    if object_bytes > owner.objects.max_bytes or object_count > owner.objects.max_objects:
        raise StratboxRuntimeError('evidence.capacity_exhausted')
    if (max_files is not None and object_count + 3 > max_files
            or max_bytes is not None and initial_database_bytes + object_bytes > max_bytes
            or max_file_bytes is not None and (initial_database_bytes > max_file_bytes
                or any(ref.size > max_file_bytes for ref in additions))):
        raise StratboxValueError('journal.checkpoint_size_limit')
    for ref in refs:
        owner.objects.put_raw(ref, live.objects._read(ref))
    return page_size, object_bytes


def install_suffix(owner, live, temporary, *, after):
    """Write staged relations inside the caller's single ledger transaction."""
    if not owner._db.in_transaction:
        raise StratboxValueError('evidence.query_invalid')
    for table, identity in (('accepted_uses', 'accepted_id'), ('acceptance_groups', 'commit_id')):
        name = temporary[table]
        owner._db.execute('UPDATE main.' + table + ' SET retired=(SELECT b.retired FROM ' + name +
            ' b WHERE b.' + identity + '=main.' + table + '.' + identity + ')')
        owner._db.execute('INSERT INTO main.' + table + ' SELECT b.* FROM ' + name +
            ' b WHERE NOT EXISTS(SELECT 1 FROM main.' + table + ' a WHERE a.' + identity + '=b.' + identity + ')')
    # A surviving owner is authoritative for active grants
    # and edges. Unioning these would revive retired grants.
    for table in ('authority', 'edges', 'basis_uses', 'change_observations', 'publication_heads', 'publication_work'):
        owner._db.execute('DELETE FROM main.' + table)
        owner._db.execute('INSERT INTO main.' + table + ' SELECT * FROM ' + temporary[table])
    for table,keys in (('product_editions',('accepted_id',)),('product_transitions',('transition_id',)),
            ('product_delivery_intents',('delivery_id',)),('product_delivery_outcomes',('delivery_id','identity'))):
        match=' AND '.join('a."'+key+'"=b."'+key+'"' for key in keys)
        owner._db.execute('INSERT INTO main.'+table+' SELECT b.* FROM '+temporary[table]+
            ' b WHERE NOT EXISTS(SELECT 1 FROM main.'+table+' a WHERE '+match+')')
    owner._db.execute('DELETE FROM main.product_slots')
    owner._db.execute('INSERT INTO main.product_slots SELECT * FROM recovery_suffix_product_slots')
    owner._db.execute("DELETE FROM roots WHERE owner_type<>'fact' OR CAST(owner_id AS INTEGER)>?", (after,))
    owner._db.execute('INSERT OR IGNORE INTO roots SELECT * FROM recovery_suffix_roots')
    owner._db.execute('INSERT INTO facts SELECT * FROM recovery_suffix_facts WHERE sequence>? ORDER BY sequence', (after,))
    # Saved pending charges remain conservative until the
    # recovered seed replays and acknowledges this union.
    owner._db.execute('INSERT INTO projection_charges SELECT * FROM recovery_suffix_projection_charges WHERE true '
        'ON CONFLICT(sequence) DO UPDATE SET records=max(records,excluded.records),bytes=max(bytes,excluded.bytes)')
    owner._db.execute("UPDATE ledger_meta SET value=? WHERE key='tail'", (str(live._tail),))
    owner._db.execute("UPDATE ledger_meta SET value=? WHERE key='archived'", (str(max(owner._archived, live._archived)),))
    owner._db.execute("UPDATE ledger_meta SET value=? WHERE key='generation'", (str(live._generation),))
    for key in ('lifecycle_change_floor','lifecycle_change_count',
            *(table+'_count' for table in PRODUCT_TABLES if table!='product_slots')):
        value=live._db.execute('SELECT value FROM ledger_meta WHERE key=?',(key,)).fetchone()
        if value is None:raise StratboxValueError('evidence.ledger_corrupt')
        owner._db.execute('UPDATE ledger_meta SET value=? WHERE key=?',(value[0],key))
    for name, cursor in owner._db.execute("SELECT name,sequence FROM recovery_suffix_consumers WHERE name<>'source-state'"):
        owner._db.execute('INSERT INTO consumers VALUES(?,?) ON CONFLICT(name) DO UPDATE SET sequence=excluded.sequence', (name, cursor))


def check_installed_size(owner, page_size, object_bytes, *, max_bytes, max_file_bytes):
    database_bytes = owner._db.execute('PRAGMA main.page_count').fetchone()[0] * page_size
    if (max_file_bytes is not None and database_bytes > max_file_bytes
            or max_bytes is not None and database_bytes + object_bytes > max_bytes):
        raise StratboxValueError('journal.checkpoint_size_limit')

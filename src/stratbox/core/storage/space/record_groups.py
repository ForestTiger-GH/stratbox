"""One request-bound managed record publication with optimistic generation control."""
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.statistical_csv import coverage_proof
from stratbox.shared.data.space.layout import coordinate, relative_path


class RecordCommit:
    """A closed store capability. The command cannot choose a path or widen the slot."""

    def __init__(self, store, prefix, filename, *, asset, target, issue, table, profile,
                 selection, source_identity, expected_generation, observe_availability=False):
        self._store = store
        self._prefix = coordinate(prefix)
        self._filename = relative_path(filename)
        self._profile = profile
        self._observe_availability = observe_availability
        if type(expected_generation) is not str:
            raise ValueError('records.generation_required')
        self._slot = dict(operation='records.commit', provider_scope=store.space_id, prefix=prefix,
                          filename=filename, target=target, issue=issue, table=table, asset=asset,
                          profile_identity=profile.identity, selection_id=selection,
                          source_identity=source_identity, expected_generation=expected_generation)
        self.request = fingerprint(self._slot)

    def describe(self, request):
        if request != self.request:
            raise ValueError('records.request_changed')
        return dict(self._slot, request=request)

    def _receipt(self, ref):
        if (ref.role != 'records' or ref.prefix != self._prefix or ref.metadata.get('request') != self.request
                or ref.metadata.get('table_sha256') != ref.sha256 or not self._store.check_members((ref,))
                or self._store.probe(ref) != 'ready'):
            raise ValueError('records.postcondition_failed')
        return dict(request=self.request, operation='records.commit', provider_scope=self._store.space_id,
                    group=ref.metadata['group_identity'], references=(ref.key,), digests=(ref.sha256,),
                    status='confirmed', generation=ref.key)

    def reconcile(self, request):
        self.describe(request)
        return next((self._receipt(ref) for ref in reversed(self._store.list('records', self._prefix))
                     if ref.prefix == self._prefix and ref.metadata.get('request') == request), None)

    def commit(self, request, group):
        slot = self.describe(request)
        descriptor = group['descriptor']
        if (group['identity'] != fingerprint(descriptor)
                or any(descriptor[key] != slot[key] for key in
                       ('target', 'issue', 'table', 'profile_identity', 'selection_id', 'source_identity'))):
            raise ValueError('records.slot_conflict')
        member = 'table/part-0001.csv'
        coverage = coverage_proof(descriptor)
        denominator = fingerprint((coverage.scope, coverage.expected, coverage.excluded))
        metadata = dict(coverage_complete=coverage.complete, denominator_identity=denominator,
                        controls=coverage.controls, target=slot['target'], asset_id=slot['asset'], issue=slot['issue'],
                        issue_id=slot['issue'], schema=descriptor['schema'], writer=descriptor['writer'],
                        table=descriptor['table'], edition=descriptor['edition'],
                        profile_id=descriptor['profile_id'], selection_id=slot['selection_id'],
                        table_sha256=descriptor['sha256'], row_count=descriptor['row_count'],
                        descriptor=descriptor, request=request, group_identity=group['identity'],
                        record_names={member: self._filename}, member_sha256={member: descriptor['sha256']})
        if self._observe_availability:
            from datetime import datetime, timezone
            metadata['known_at'] = datetime.now(timezone.utc).isoformat()
        ref = self._store.commit_record_group(
            self._prefix, member, group['data'], metadata=metadata, basis=request,
            expected_generation=slot['expected_generation'])
        return self._receipt(ref)

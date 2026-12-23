"""Managed command segments with request-bound Universe capabilities."""
from __future__ import annotations

from stratbox.sdk._requests import logical, request_digest
from stratbox.sdk.space.results.receipts import receipt


class UniverseAccess:
    """One exact request. No general store or mutable SDK object crosses a command port."""

    def __init__(self, space, operation, arguments, checkpoint):
        self._universe = space.universe
        self._operation = operation
        self._arguments = arguments
        self._checkpoint = checkpoint
        self._scope = space.store.space_id
        self._verified = None
        self.request = request_digest(logical([self._scope, space._catalog.identity, operation, arguments]))

    def describe(self, request):
        if request != self.request:
            raise ValueError('Universe request binding changed.')
        return {'request': request, 'operation': self._operation.removeprefix('operation.'),
                'provider_scope': self._scope}

    def _invoke(self, request, *, reconcile=False):
        intent = self.describe(request)
        if intent['operation'] not in {'universe.integrate', 'universe.derive'}:
            raise ValueError('A read-only selection cannot commit model changes.')
        method = self._universe.reconcile if reconcile else self._universe.execute
        result = method(self._operation, checkpoint=self._checkpoint, **self._arguments)
        if result is None and reconcile:
            return None
        snapshot = result.to_dict()
        self._verified = logical(snapshot)
        return dict(intent, status='confirmed', snapshot=snapshot,
                    snapshot_id=snapshot['snapshot_id'], content_sha256=snapshot['content_sha256'])

    def verify_returned(self, snapshot):
        """A durable receipt can skip commit. Recheck its exact input policies and SQL evidence."""
        if self._verified is None:
            self._invoke(self.request, reconcile=True)
        if self._verified is None or logical(snapshot) != self._verified:
            raise ValueError('universe.snapshot_changed')

    def commit(self, request):
        from stratbox.core.storage.filestore import MutationRejected
        try:
            return self._invoke(request)
        except ValueError as exc:
            # These admission checks run before SQL commit or roll back the transaction.
            # Uncertain publication, storage and manifest failures must still reconcile.
            if str(exc) in {'universe.partial_inputs', 'universe.invalid_policy',
                            'universe.unresolved_inputs', 'universe.insufficient_facts',
                            'universe.raw_row_limit', 'universe.row_limit', 'universe.field_limit',
                            'universe.unmapped_limit', 'universe.stage_limit', 'universe.no_observations',
                            'universe.derived_proof_mismatch', 'universe.derivation_unqualified',
                            'universe.derived_parent_invalid', 'universe.derived_coverage_invalid',
                            'universe.derived_coordinate_invalid', 'universe.derived_denominator_invalid'}:
                raise MutationRejected(str(exc)) from exc
            raise

    def reconcile(self, request):
        return self._invoke(request, reconcile=True)

    def slice(self, request):
        if self.describe(request)['operation'] != 'universe.slice':
            raise ValueError('A snapshot write cannot select an unrelated slice.')
        return self._universe.execute(self._operation, checkpoint=self._checkpoint,
                                      **self._arguments).to_dict()


def execute_operation(space, run):
    from stratbox.sdk.space.planning.requirements import thaw
    from stratbox.shared.data.codecs.identity import fingerprint
    args = thaw(run.plan.arguments)
    task = run.plan.task
    from stratbox.actions.products.office_density import TABLE_ID
    if task == TABLE_ID:
        from stratbox.sdk.space.execution.density import publish
        return publish(space, run, **args)
    action = 'operation.universe.integrate' if task == 'universe.integrate' else task
    is_model = action.startswith('operation.universe.')
    providers = {}
    if is_model:
        access = UniverseAccess(space, action, args, run.check_cancelled)
        providers['universe'] = access
        inputs = {'request': access.request}
    else:
        inputs = dict(run.plan.arguments)
    if action == 'operation.records.retain':
        bound = space.retain_records(**args)
        refs = bound['references']
        return receipt(space, task, refs, request=args,
                       values={**bound, 'references': tuple(r.key for r in refs)},
                       manifest={'record_group': bound['group']['identity']})
    if action == 'operation.records.open' and 'reference' in args:
        outputs = space.open_records(**args)
    elif action == 'regional.stationary_offices_per_100k':
        from stratbox.sdk.space.comparison import stationary_offices_per_100k
        query = dict(args)
        retain = query.pop('retain_records', False)
        outputs = stationary_offices_per_100k(space, run=run, **query)
        if retain and outputs['assessment'].status == 'complete':
            from stratbox.sdk.space.execution.density import retain_density
            refs = retain_density(space, run, outputs, query)
            return receipt(space, task, refs, request=args, dataset=outputs['dataset'],
                           assessment=outputs['assessment'], manifest={
                               'comparison_scope': outputs['proof']['scope_identity'],
                               'outcome': {'execution': 'succeeded', 'coverage': 'complete'}})
    else:
        with run.open_box(extra_providers=providers) as box:
            plan = box.prepare(action, inputs=inputs)
            outputs = run.record_prepared(box, plan, 'processing',
                lambda result: {name: result.output(name) for name in result.outputs})
    proof = {'operation': action, 'request_digest': run.plan.digest,
             'ports': {key: fingerprint(value) for key, value in outputs.items()}}
    if is_model and 'snapshot' in outputs:
        # Keep the original typed snapshot usable via primary() across restarts.
        access.verify_returned(outputs['snapshot'])
        proof['snapshot'] = logical(outputs['snapshot'])
    else:
        proof['lifetime'] = 'session'
    status = getattr(outputs.get('assessment'), 'status', 'complete')
    if 'snapshot' in proof:
        status = proof['snapshot']['coverage']
    return receipt(space, task, (), request=args, values=outputs, dataset=outputs.get('dataset'),
                   assessment=outputs.get('assessment'),
                   manifest={'value_proof': proof, 'outcome': {
                       'execution': {'complete': 'succeeded', 'failed': 'failed'}.get(status, 'partial'),
                       'coverage': status}})

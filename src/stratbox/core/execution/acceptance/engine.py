"""Prepare private logical groups and publish their atomic commitments."""
from __future__ import annotations
from collections.abc import Mapping
from dataclasses import dataclass, replace
from itertools import chain
from types import MappingProxyType
from stratbox.shared.errors.failures import ExecutionFailure, error_code
from stratbox.core.execution.runner.accounting import account_inputs, account_outputs
from stratbox.core.execution.acceptance.uses import output_use
from stratbox.core.execution.acceptance.index import AcceptedIndex, snapshot_inputs, reference_records
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.state_evidence import AcceptedUseRef, MAX_RELIANCE_OBLIGATIONS
from stratbox.core.execution.coordinator.synchronization import outside
from stratbox.core.execution.state.transitions import is_usable_completion

from stratbox.core.execution.acceptance.validation import validate as _validate


@dataclass(frozen=True)
class PreparedAcceptance:
    outputs: Mapping
    outcome: str
    findings: tuple
    records: Mapping

    def select(self, task, outcome):
        """Keep the prepared values admitted for the final candidate outcome."""
        if outcome == self.outcome:
            return self
        ports = task.spec.command.outputs
        outputs = {name: value for name, value in self.outputs.items()
            if outcome in ports[name].outcomes}
        return replace(self, outputs=MappingProxyType(outputs), outcome=outcome,
            records=MappingProxyType({}))


@dataclass(frozen=True)
class AcceptancePublication:
    commit_id: str
    kind: str
    outcome: str
    outputs: Mapping
    output_uses: Mapping
    output_records: Mapping
    diagnostic_refs: tuple[str, ...]
    members: tuple[Mapping, ...]
    accepted_keys: frozenset[str]
    victims: tuple[str, ...]
    stream_id: str | None


@dataclass(frozen=True)
class ConfirmedAcceptance:
    outputs: Mapping
    output_uses: Mapping
    output_records: Mapping
    accepted_keys: frozenset[str]
    victims: tuple[str, ...]


class Acceptance:
    def __init__(self, *, values, condition, worker_local, settings, commit_group, pinned, authority,
                 prepare_value, retain_prepared, release_prepared, input_reliance_admission, stream_id=None):
        self.values, self.condition, self.worker_local = values, condition, worker_local
        self.settings, self.commit_group = settings, commit_group
        self.pinned, self.authority = pinned, authority
        self.prepare_value = prepare_value
        self._retain_prepared = retain_prepared
        self._release_prepared = release_prepared
        self.input_reliance_admission = input_reliance_admission
        self.stream_id = stream_id
        self.records = AcceptedIndex()

    def snapshot_for(self, run, task, inputs=None):
        return task.accepted_snapshot if task.accepted_snapshot is not None else snapshot_inputs(
            self.records, self.values, run, task, inputs)

    def input_keys(self, run, task, inputs):
        return {record['id'] for record in self.snapshot_for(run, task, inputs).records}

    def result_keys(self, run, outputs):
        references = getattr(run.plan, 'outputs', {})
        return {record['id'] for name, value in outputs.items()
            for record in reference_records(self.records, self.values, run, references.get(name, value), value)}

    def result_uses(self, run, outputs):
        references = getattr(run.plan, 'outputs', {})
        return {name: tuple(dict.fromkeys(record['accepted_use_ref']
            for record in reference_records(self.records, self.values, run, references.get(name, value), value)
            if 'accepted_use_ref' in record)) for name, value in outputs.items()}

    def validate(self, task, outputs, outcome):
        command = task.spec.command
        if outcome == "partial" and not command.acceptance.partial_allowed:
            raise ExecutionFailure("completion.partial_not_allowed")
        if set(outputs) - command.outputs.keys(): raise ExecutionFailure("output.unknown")
        selected = {}
        for name, port in command.outputs.items():
            if outcome not in port.outcomes: continue
            if name in outputs:
                _validate(port, outputs[name]); selected[name] = outputs[name]
            elif port.required:
                raise ExecutionFailure('output.required', context={"subject":name})
        if not selected and not is_usable_completion(outcome):
            return selected
        command.acceptance.validate(selected)
        return selected


    def prepare(self, run, task, completion, accepted_index):
        """Seal, validate and describe a logical use on a bounded worker."""
        self.worker_local.active = True
        lease_id = run.run_id + ':' + task.spec.task_id
        try:
            from stratbox.core.execution.acceptance.qualifications import qualify_record
            from stratbox.core.execution.acceptance.records import accepted_record, accepted_metadata
            from stratbox.core.execution.context import _LockedMeter
            from stratbox.shared.data.processing import processing_basis
            outputs, outcome, findings = completion.outputs, completion.outcome, completion.findings
            logical = self.logical_outputs(run, task, outputs)
            with self.condition:
                cancelled = run.cancel_requested or task.cancelled
                journal_failed = run.journal_failed
            outcome = 'cancelled' if cancelled and outcome != 'unknown' else outcome
            selected = self.validate(task, logical, outcome)
            owner = 'acceptance:' + run.run_id + ':' + task.spec.task_id
            # Validation can select the complete physical bundle unchanged.
            # Pin that exact mapping for this logical use. Filtering, reordering
            # or rebinding even one member requires a separate sealed bundle.
            if len(outputs) == len(selected) and all(
                    name is other and value is chosen
                    for (name, value), (other, chosen) in zip(outputs.items(), selected.items())):
                selected = outputs
            selected = self.values.seal(selected, owner, as_bundle=True)
            if not task.physical_producer and not journal_failed and (not cancelled or selected):
                meter = _LockedMeter(run.meter, self.condition)
                cells_before = account_inputs(meter, task.owned_inputs)
                account_outputs(meter, selected if cancelled else logical,
                    cells_before=cells_before, output_owner=(run.run_id, task.spec.task_id))
                if completion.consumed_basis or completion.qualifications:
                    account_outputs(meter,
                        {'evaluations': (completion.consumed_basis, completion.qualifications)},
                        cells_before=meter.used('cells'),
                        output_owner=(run.run_id, task.spec.task_id, 'evaluations'))
            records = {}
            usable = is_usable_completion(outcome)
            reliance = task.input_reliance
            common = reliance.obligations if usable else reliance.declared
            if usable:
                command = task.spec.command
                # Dynamic graph containers are sealed here; their children are
                # already private and retain their existing descriptors.
                self.values.seal(task.owned_inputs, owner, as_bundle=True)
                try:
                    basis = processing_basis(task.owned_inputs, action_id=command.id,
                        method=command.method, settings=command.settings, parameters=task.bound_parameters,
                        build_identity=run.plan.build_identity, _input_identity=self.values.processing_identity)
                except ValueError as error:
                    if error_code(error) != 'value.unsealed_processing_input':
                        raise
                    # A safely owned native runtime value can execute without
                    # acquiring fabricated reusable or portable authority.
                    basis = None
                for name, value in selected.items():
                    key = self.values.identity(value)
                    if key is None or basis is None:
                        continue
                    record = accepted_record(self.values, self.authority, run, task, name, value, task.owned_inputs,
                        value_identity=key, basis=basis, accepted_index=accepted_index)
                    qualify_record(record, run=run, task=task, name=name, value=value,
                        inputs=task.owned_inputs, outputs=selected, accepted_inputs=accepted_index, values=self.values,
                        prepare_value=self.prepare_value, lease_id=lease_id,
                        consumed_basis=completion.consumed_basis, evaluations=completion.qualifications)
                    output_port = task.spec.command.outputs[name]
                    if output_port.qualification_requirements:
                        output_port.validate_qualifications(record.get('qualification_claims', ()),
                            authority=lambda claim: claim.subject.pending_member == name
                                and claim.subject.value_identity == key)
                    record['required_input_qualifications'] = tuple(dict.fromkeys((
                        *common, *record.get('required_input_qualifications', ()))))
                    records[name] = record
            with self.condition:
                cancelled = run.cancel_requested or task.cancelled
            if outcome != 'cancelled' and (not cancelled or outcome == 'unknown'):
                per_record = tuple(record['required_input_qualifications'] for record in records.values())
                if usable:
                    # Session-only members each carry the common package in the envelope.
                    serialized_count = sum(map(len, per_record)) + (len(selected) - len(records)) * len(common)
                    if serialized_count > MAX_RELIANCE_OBLIGATIONS:
                        raise ExecutionFailure('qualification.authority_required')
                obligations = tuple(dict.fromkeys(chain(common, *per_record)))
                try:
                    self.input_reliance_admission.recheck(obligations)
                except Exception:
                    with self.condition:
                        cancelled = run.cancel_requested or task.cancelled
                    if not cancelled or outcome == 'unknown':
                        raise
            if cancelled and outcome not in {'cancelled', 'unknown'}:
                candidate = PreparedAcceptance(MappingProxyType(selected), outcome, findings, MappingProxyType({}))
                return candidate.select(task, 'cancelled')
            for name, record in records.items():
                value = selected[name]
                manifest = accepted_metadata(record, value, inputs=task.owned_inputs, outputs=selected)
                payload = self.values.prepare_payload(value, prepare=self.prepare_value,
                    retain=self._retain_prepared, lease_id=lease_id)
                manifest['payload_status'] = 'retained' if payload is not None else 'session_only'
                if payload is not None:
                    manifest['value_payload_ref'] = payload
                record['manifest'] = manifest
            return PreparedAcceptance(MappingProxyType(selected), outcome, findings,
                MappingProxyType({name: MappingProxyType(record) for name, record in records.items()}))
        finally:
            self.worker_local.active = False


    def reserve(self, records):
        """Plan local index capacity before publishing the durable group."""
        incoming = {record['id']: record for record in records.values()}
        needed = len(self.records) + len(incoming.keys() - self.records.keys()) - self.settings.max_accepted_values
        components = self.records.component_count + sum(len(record.get('components', ()))
            - len(self.records[key].get('components', ())) if key in self.records
            else len(record.get('components', ())) for key, record in incoming.items())
        victims = []
        if needed > 0 or components > self.records.max_components:
            pinned = set(incoming)
            pinned.update(self.pinned())
            for key, record in self.records.items():
                if key in pinned:
                    continue
                victims.append(key)
                needed -= 1
                components -= len(record.get('components', ()))
                if needed <= 0 and components <= self.records.max_components:
                    break
            if needed > 0 or components > self.records.max_components:
                raise ExecutionFailure('value.acceptance_metadata_capacity_exhausted')
        return frozenset(incoming), tuple(victims)

    def release_prepared(self, run, task):
        """Drop temporary object protection after the outcome is established."""
        with outside(self.condition):
            self._release_prepared(run.run_id + ':' + task.spec.task_id)

    def build_publication(self, run, task, candidate, findings):
        """Build the exact group while its proposal is still private."""
        if not candidate.outputs:
            return None
        accepted = is_usable_completion(candidate.outcome)
        records = {name: record for name, record in candidate.records.items()
            if name in candidate.outputs} if accepted else {}
        incoming, victims = self.reserve(records) if accepted else (frozenset(), ())
        uses = {name: output_use(run, task, name, outcome=candidate.outcome) for name in candidate.outputs}
        command = task.spec.command
        session_reliance = task.input_reliance.obligations if accepted and len(records) != len(uses) else ()
        members = []
        for name, value in candidate.outputs.items():
            record = records.get(name)
            metadata = dict(record['manifest']) if record is not None else {
                'payload_status': 'session_only',
                'value_kind': type(value).__module__ + ':' + type(value).__qualname__}
            if record is None and session_reliance:
                metadata['required_input_qualifications'] = session_reliance
            metadata.update(uses[name].fact())
            metadata.update(output_name=name, action_stage=command.action_stage,
                data_stage=command.data_stages.get(name), output_authority_epoch=2)
            members.append(MappingProxyType(metadata))
        commit_id = fingerprint(('acceptance', 2, run.run_id,
            task.spec.task_id, tuple(candidate.outputs), candidate.outcome))
        kind = 'acceptance.committed' if accepted else 'output.reported'
        records = self._bind_records(records, self.stream_id) if self.stream_id is not None else MappingProxyType(records)
        return AcceptancePublication(commit_id, kind, candidate.outcome, candidate.outputs,
            MappingProxyType(uses), records,
            tuple(item.diagnostic_id for item in findings), tuple(members), incoming, victims, self.stream_id)

    def publish(self, run, task, publication):
        """Publish the reserved group and preserve the journal's uncertainty."""
        fact = self.commit_group(run, publication.kind, task, commit_id=publication.commit_id,
            records=publication.members, outcome=publication.outcome,
            diagnostic_refs=publication.diagnostic_refs)
        if fact is None:
            failure = next((item for item in run.diagnostics
                if item.code == 'journal.publication_failed' and item.cause_refs), None)
            raise ExecutionFailure(failure or 'journal.publication_failed',
                outcome='unknown' if run.acceptance_unknown else 'failed')
        return fact

    @staticmethod
    def _bind_records(unbound, stream_id):
        records = {}
        for name, record in unbound.items():
            ref = AcceptedUseRef(stream_id, record['id'], record['value_identity'])
            claims = tuple(replace(claim, subject=claim.subject.bind(ref))
                for claim in record.get('qualification_claims', ()))
            records[name] = MappingProxyType({**record, 'accepted_use_ref': ref,
                'qualification_claims': claims})
        return MappingProxyType(records)

    def confirmed(self, publication, fact):
        if publication.stream_id is not None and publication.stream_id != fact.stream_id:
            raise ExecutionFailure('acceptance.commit_unknown', outcome='unknown')
        records = (publication.output_records if publication.stream_id is not None else
            self._bind_records(publication.output_records, fact.stream_id))
        return ConfirmedAcceptance(publication.outputs, publication.output_uses,
            records, publication.accepted_keys, publication.victims)

    def apply(self, confirmed):
        """Install the confirmed runtime index in the coordinator's lock."""
        for key in (*confirmed.victims, *confirmed.accepted_keys):
            self.records.pop(key, None)
        for record in confirmed.output_records.values():
            self.records[record['id']] = record


    def logical_outputs(self, run, task, outputs):
        from stratbox.core.materials.attribution import apply_logical_output_policy
        return apply_logical_output_policy(task.spec.command.logical_output, inputs=task.owned_inputs, outputs=outputs)



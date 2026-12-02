"""Bounded derived catalog readiness, distinct from runtime acceptance.

A method declaration, a passing refusal test and a publisher-qualified result
are separate facts. Scoped engineering evidence never grants data authority or
broadens the declared scientific competence of its source record.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from stratbox.actions.model.immutable import fingerprint, freeze


@dataclass(frozen=True, slots=True)
class BindingVerification:
    target_id: str
    action_id: str
    catalog_identity: str
    source_digest: str
    binding_identity: str
    scope: Mapping
    kind: str
    assertion_outcome: str
    execution_outcome: str
    references: tuple[str, ...]
    qualification_outcome: str = 'not_assessed'
    material_identities: tuple[str, ...] = ()
    environment_checked_at: str | None = None
    occurrence: str = 'record'

    def __post_init__(self):
        if (not all(isinstance(value, str) and value for value in (
                self.target_id, self.action_id, self.catalog_identity,
                self.source_digest, self.binding_identity))
                or not isinstance(self.scope, Mapping) or not self.scope
                or self.kind not in {'controlled', 'publisher', 'historical', 'workload', 'environment'}
                or self.occurrence not in {'record', 'publication'}
                or self.assertion_outcome not in {'passed', 'failed', 'skipped', 'not_run'}
                or self.execution_outcome not in {'succeeded', 'refused', 'failed', 'partial', 'not_run',
                    'available', 'unavailable', 'exceeded'}):
            raise ValueError('A readiness verification requires an exact binding and finite outcome scope.')
        for name in ('references', 'material_identities'):
            values = tuple(getattr(self, name))
            if not values and name == 'references' or any(not isinstance(value, str) or not value for value in values):
                raise ValueError('Readiness evidence requires exact nonempty references.')
            object.__setattr__(self, name, values)
        if self.kind in {'publisher', 'historical'} and not self.material_identities:
            raise ValueError('Publisher and historical qualification require exact material identities.')
        if self.kind == 'environment' and not self.environment_checked_at:
            raise ValueError('An environment observation requires its check time.')
        object.__setattr__(self, 'scope', freeze(self.scope))


def _records(snapshot):
    for domain_id, domain in sorted(snapshot.domains.domains.items()):
        groups = (('series', domain.series), ('calculation', domain.calculations),
                  ('product', domain.products), ('feed', domain.common.get('publications', {})))
        for kind, records in groups:
            for target_id, record in sorted(records.items()):
                yield domain_id, kind, target_id, record, 'record'
                publication = getattr(record, 'publication', None)
                if publication is not None and getattr(publication, 'commands', None):
                    yield domain_id, kind, target_id, publication, 'publication'


def _scope(record, spec):
    applicability = spec.applicability
    lifecycle = record.lifecycle
    return {'date_from': applicability.date_from.isoformat() if applicability.date_from else None,
        'date_until': applicability.date_until.isoformat() if applicability.date_until else None,
        'formats': tuple(sorted(applicability.formats)),
        'source_ids': tuple(sorted(applicability.source_ids)),
        'measurement': lifecycle.measurement if lifecycle else 'unknown',
        'applicability_mode': lifecycle.applicability_mode if lifecycle else 'unknown',
        'expected_scope': lifecycle.expected_scope if lifecycle else 'unknown',
        'scientific_scope': lifecycle.scientific_scope if lifecycle else 'unknown',
        'predicates': tuple(fingerprint(value) for value in applicability.predicates)}


def _base_row(snapshot, domain_id, kind, target_id, record, action_id, spec,
              source_digest, resolve_methods, occurrence, facts):
    lifecycle = record.lifecycle
    declared = action_id in snapshot.actions.definitions
    row = {'row_id': target_id + '/' + occurrence + '/' + action_id, 'domain_id': domain_id,
        'target_id': target_id, 'target_kind': kind, 'action_id': action_id,
        'occurrence': occurrence, 'publication_id': getattr(record, 'id', None) if occurrence == 'publication' else None,
        'method': spec.method.locator, 'binding_identity': fingerprint(spec),
        'catalog_identity': snapshot.identity, 'source_digest': source_digest,
        'scope_origin': 'declaration', 'scope': _scope(record, spec),
        'applicability': 'out_of_scope' if lifecycle and lifecycle.applicability_mode == 'unsupported' else 'unknown',
        'implementation': 'declared_only', 'composition': 'validated' if declared else 'invalid',
        'controlled_verification': 'not_run', 'publisher_verification': 'not_run',
        'historical_verification': (), 'environment': 'not_checked',
        'environment_checked_at': None, 'operational_verification': 'unmeasured',
        'assertion_outcome': 'not_run', 'execution_outcome': 'not_run',
        'qualification_outcome': 'not_assessed', 'evidence': (),
        'material_identities': (), 'limitations': lifecycle.limitations if lifecycle else ('Lifecycle is absent.',),
        'required_providers': tuple(sorted(spec.applicability.required_providers))}
    if resolve_methods:
        try:
            spec.method.resolve()
        except (ImportError, AttributeError, TypeError, ValueError) as error:
            row['implementation_problem'] = type(error).__name__
            # A missing optional external backend does not erase the authored
            # implementation. Internal import defects remain implementation
            # failures, separately from availability of installed providers.
            missing = getattr(error, 'name', None)
            module = spec.method.locator.partition(':')[0]
            if (isinstance(error, ModuleNotFoundError) and missing and not missing.startswith('stratbox')
                    and module != missing and not module.startswith(missing + '.')):
                from datetime import datetime, timezone
                row['implementation'] = 'implemented'
                row['environment'] = 'unavailable'
                row['environment_checked_at'] = datetime.now(timezone.utc).isoformat()
        else:
            row['implementation'] = 'implemented'
    if facts is not None and row['applicability'] != 'out_of_scope':
        required = {key for key, active in (('format', bool(spec.applicability.formats)),
            ('source_id', bool(spec.applicability.source_ids)),
            ('date', bool(spec.applicability.date_from or spec.applicability.date_until))) if active}
        if all(facts.get(key) is not None for key in required):
            try:
                spec.applicability.assess(facts)
            except ValueError:
                row['applicability'] = 'out_of_scope'
            else:
                row['applicability'] = 'applicable'
    return row


def _scoped_row(base, verification, index):
    row = dict(base, row_id=base['row_id'] + '/evidence/' + str(index),
        scope_origin='executed_evidence', scope=verification.scope,
        assertion_outcome=verification.assertion_outcome,
        execution_outcome=verification.execution_outcome,
        qualification_outcome=verification.qualification_outcome,
        evidence=verification.references, material_identities=verification.material_identities)
    positive = verification.assertion_outcome == 'passed' and verification.execution_outcome == 'succeeded'
    if verification.kind == 'controlled':
        row['controlled_verification'] = verification.assertion_outcome
    elif verification.kind == 'publisher':
        row['publisher_verification'] = ('passed_in_scope' if positive
            and verification.qualification_outcome in {'complete', 'qualified'} else 'failed'
            if verification.assertion_outcome == 'failed' else 'not_run')
    elif verification.kind == 'historical':
        row['historical_verification'] = ({'scope': verification.scope,
            'outcome': 'passed_in_scope' if positive else verification.execution_outcome,
            'materials': verification.material_identities},)
    elif verification.kind == 'workload':
        row['operational_verification'] = ('passed_in_envelope' if positive else 'exceeded'
            if verification.execution_outcome == 'exceeded' else 'unmeasured')
    else:
        row['environment'] = (verification.execution_outcome
            if verification.execution_outcome in {'available', 'unavailable'} else 'not_checked')
        row['environment_checked_at'] = verification.environment_checked_at
    # Executed scope never replaces a fresh applicability assessment of the
    # supplied facts. Input acceptance remains the runtime owner's job.
    return row


def readiness_rows(snapshot, *, source_digest=None, evidence=(), resolve_methods=False,
                   domain_id=None, target_id=None, facts=None):
    """Yield declaration rows and separately addressed exact evidence scopes.

Evidence must refer to this catalog, source and complete CommandSpec identity.
Changing a setting or method invalidates its former engineering verification.
The caller verifies native artifact/JUnit identities before creating evidence;
this projection does not promote arbitrary reports into accepted data facts.
"""
    grouped = {}
    for item in evidence:
        if not isinstance(item, BindingVerification):
            raise TypeError('Expected BindingVerification engineering evidence.')
        if item.catalog_identity != snapshot.identity or not source_digest or item.source_digest != source_digest:
            raise ValueError('Readiness evidence belongs to another catalog or source tree.')
        grouped.setdefault((item.target_id, item.action_id, item.occurrence), []).append(item)
    known = {(identifier, action, occurrence): spec for _, _, identifier, record, occurrence in _records(snapshot)
             for action, spec in record.commands.items()}
    for key, items in grouped.items():
        if key not in known or any(item.binding_identity != fingerprint(known[key]) for item in items):
            raise ValueError('Readiness evidence belongs to another method binding.')
    for owner, kind, identifier, record, occurrence in _records(snapshot):
        if domain_id is not None and owner != domain_id or target_id is not None and identifier != target_id:
            continue
        for action_id, spec in sorted(record.commands.items()):
            base = _base_row(snapshot, owner, kind, identifier, record, action_id,
                spec, source_digest, resolve_methods, occurrence, facts)
            yield freeze(base)
            for index, item in enumerate(grouped.get((identifier, action_id, occurrence), ())):
                yield freeze(_scoped_row(base, item, index))


def readiness_page(snapshot, *, limit=100, after=None, **options):
    """Read a bounded page with a cursor pinned to the snapshot and full query."""
    if type(limit) is not int or not 1 <= limit <= 1000:
        raise ValueError('Readiness page limit must be between 1 and 1000.')
    options = dict(options)
    if 'evidence' in options:
        options['evidence'] = tuple(options['evidence'])
    query = snapshot.identity + ':' + fingerprint(options) + ':'
    if after is not None and (not isinstance(after, str) or not after.startswith(query)):
        raise ValueError('Readiness cursor belongs to another catalog or selected query.')
    previous = after[len(query):] if after else None
    rows, seen = [], previous is None
    for row in readiness_rows(snapshot, **options):
        if not seen:
            seen = row['row_id'] == previous
            continue
        if len(rows) == limit:
            return freeze({'schema': 'stratbox.wave-vi-readiness/1',
                'catalog_identity': snapshot.identity, 'rows': tuple(rows),
                'next_cursor': query + rows[-1]['row_id']})
        rows.append(row)
    if not seen:
        raise ValueError('Readiness cursor is absent from the selected scope.')
    return freeze({'schema': 'stratbox.wave-vi-readiness/1',
        'catalog_identity': snapshot.identity, 'rows': tuple(rows), 'next_cursor': None})

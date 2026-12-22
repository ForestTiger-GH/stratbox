"""Every admitted neutral value has an authored, nonempty portable witness.

The fixtures describe one small source observation and its evidence, processing,
history, physical formats and diagnostics. New registry entries require an
explicit fixture decision; constructor inference never manufactures witnesses.
"""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from io import BytesIO
import json
import struct
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from stratbox.shared.data.archives import ArchiveMemberSelection, ArchiveInventoryMember, ArchiveInventory
from stratbox.shared.data.assessment import ProcessingFinding, CoverageCoordinate, CoverageAssessment, Assessment, UpdateAssessment
from stratbox.shared.data.calculations import FormulaSpec
from stratbox.shared.data.coverage import SelectedScopeCoverage, CoverageDimension, SnapshotCoverage
from stratbox.shared.data.datasets.models import SourceDataset, IntegratedDataset, DerivedDataset, SnapshotRef
from stratbox.shared.data.dbf import DBFHeaderEvidence, DBFEncodingOverride, DBFPreservationPolicy, DbfEvidence, DBFField, DBFRecord
from stratbox.shared.data.history.membership import HISTORY_SCHEMA, HistoryMembership
from stratbox.shared.data.history.models import ValidationCertificate, PublicationRevision, HistoryLimits, HistoryMember, HistoryRow, HistoryCandidate, HistoryExpectation, RevisionDecision, RevisionDecisions, dataset_content_identity
from stratbox.shared.data.history.policy import RevisionPolicy
from stratbox.shared.data.journal import JournalFact, JournalPage, JournalCheckpoint
from stratbox.shared.data.state_evidence import ObjectRef, AcceptedUseRef, AuthorityQuery, AuthorityDecision, DependencyEdge, DependencyPage
from stratbox.shared.data.materials.acquisition import RequestSpec, FetchEvidence, BoundFetchEvidence, ReadEvidence, RetainedRepresentation, request_identity, representation_identity
from stratbox.shared.data.materials.attribution import SourceClaim, IdentifiedMaterial
from stratbox.shared.data.materials.carriers import Material, ImmutableMaterialRef
from stratbox.shared.data.materials.effects import NamedEffectIntent, NamedMaterialReceipt
from stratbox.shared.data.materials.inspection import MaterialInspection
from stratbox.shared.data.observations import SubjectRef, MetricRef, PeriodRef, Observation
from stratbox.shared.data.physical import WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet, DocumentBlock, DocumentStructure, ConvertedMaterial
from stratbox.shared.data.processing.contracts import ProcessingRequirement, ProcessingGoal, ProcessingBasis, ReferenceAvailability, ProcessingPolicy, ProcessingDecision, ProcessingAssessment
from stratbox.shared.data.processing.state import SourceStateKey, SourceObservation, AcceptedUseSummary, SourceLink, StateProjectionCheckpoint, SourceStateQuery, SourceStateReadBudget, SourceStatePage
from stratbox.shared.data.products import View, EncodedProduct
from stratbox.shared.data.publications import PublicationAsset, PublicationListing, AssetSelection
from stratbox.shared.data.selection import SourceQuery, SourceSelection, IssueQuery, SelectionReport, SubjectChoice, ObservationQuery, MemberOutcome, observation_key
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse, ValueContext
from stratbox.shared.data.period_conversion import PeriodConversion
from stratbox.shared.time.aggregation import PeriodValue
from stratbox.shared.data.timeseries import TimeSeries, AdjustmentDiagnostics, TimeSeriesAdjustment
from stratbox.shared.data.workbook_cells import (
    SelectedWorkbookCells, SheetCells, WorkbookCell, WorkbookCells, validate_sheet_cells,
)
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.evidence import SourcePayload, AcquisitionReceipt, AcquiredSource, UsedInputReceipt, StoredBytesReceipt, MaterialReference, PublicationReceipt
from stratbox.shared.errors.contracts import ErrorRef, ContextField, ErrorDefinition, ErrorCategory, DiagnosticContract
from stratbox.shared.errors.occurrence import Diagnostic, DiagnosticLocation, SafeCauseSnapshot
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import exact_fingerprint, fingerprint
from stratbox.shared.data.codecs.portable import restore_tree, validate_portable_tree
from stratbox.shared.data.codecs.registry import standard_type_registry
from stratbox.shared.data.codecs.schema import CodecError


NOW = datetime(2026, 11, 29, 9, 30, tzinfo=timezone.utc)
DAY = date(2026, 11, 29)
SOURCE = 'fixture.statistics'
ISSUE = '2026-11-29'


def physical_fixtures():
    """Real XLSX/DBF bytes support the small authored physical evidence."""
    from openpyxl import Workbook
    workbook = Workbook()
    workbook.active.title = 'Values'
    workbook.active['A1'] = 12.5
    workbook.create_sheet('Notes')['A1'] = 'Unselected worksheet'
    sink = BytesIO()
    workbook.save(sink)
    workbook.close()
    material = Material(sink.getvalue(), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', SOURCE)
    cell = WorkbookCell(1, 1, 'A1', Decimal('12.5'), '12.5', 'n')
    sheet = SheetCells('Values', 0, 1, 1, (cell,))
    validate_sheet_cells(sheet)
    note = WorkbookCell(1, 1, 'A1', 'Unselected worksheet', None, 'inlineStr')
    notes = SheetCells('Notes', 1, 1, 1, (note,))
    validate_sheet_cells(notes)
    cells = WorkbookCells((sheet, notes), material.identity)
    # A dBASE III table: one numeric field, one non-deleted lexical record.
    raw = bytearray(72)
    raw[0:4] = bytes((3, 126, 11, 29))
    struct.pack_into('<IHH', raw, 4, 1, 65, 6)
    raw[29] = 0x65
    raw[32:38] = b'AMOUNT'
    raw[43] = ord('N')
    raw[48:50] = bytes((5, 2))
    raw[64:] = b'\r 12.50\x1a'
    dbf_material = Material(bytes(raw), 'application/x-dbf', SOURCE)
    header = DBFHeaderEvidence(dbf_material.identity, 3, bytes((126, 11, 29)), 65, 6, 1,
                               0x65, 'cp866', 'declared_driver', True)
    field = DBFField('AMOUNT', 'N', 5, 2, 1)
    record = DBFRecord(0, False, ('12.50',))
    evidence = DbfEvidence(dbf_material, (field,), (record,), header=header,
        decoded_identity=fingerprint((dbf_material.identity, (field,), (record,), 'cp866', header)))
    return material, cell, sheet, cells, header, field, record, evidence


def standard_fixtures():
    material = Material(b'{"value":12.50}', 'application/json', SOURCE, charset='utf-8')
    identity = material.identity
    payload = SourcePayload(material.data, material.media_type, SOURCE, expected_sha256=identity.sha256, charset='utf-8')
    receipt = AcquisitionReceipt(SOURCE, identity, NOW, material.media_type, 200,
                                 'https://example.invalid/statistics.json', wire_size=identity.size)
    used = UsedInputReceipt.for_payload(payload, 'observations')
    material_ref = ImmutableMaterialRef('objects/statistics.json', identity, provider_scope='fixture-store')
    request = RequestSpec('https://example.invalid/statistics.json', source_id=SOURCE, observation_id='observation-1')
    fetch = FetchEvidence(request_identity(request), NOW, 200, identity, {'etag': 'fixture-1'}, observation_id='observation-1')
    read = ReadEvidence(material_ref.location, identity, NOW, 'fixture-store')
    coordinate = SourceCoordinate(SOURCE, family_id='fixture.family', issue_id=ISSUE, asset_id='main', material_identity=identity)
    use = SourceUse(coordinate, 'observations', 'identified', 'evidence.fixture')
    claim = SourceClaim(SOURCE, ISSUE, 'main', 'identified')
    subject = SubjectRef('fixture.region', '01')
    metric = MetricRef('balance', 'RUB', 'stock', scale=Decimal('1'))
    period = PeriodRef('as_of', as_of=DAY)
    observation = Observation(subject, metric, period, (('currency', 'RUB'),), 'resident',
                              Decimal('12.50'), 'reported', 'evidence.fixture', raw_token='12.50')
    grain = CoverageCoordinate(subject.namespace, subject.id, metric.id, 'as_of', ISSUE, 'resident', observation.dimensions)
    coverage = CoverageAssessment('fixture.scope', (grain.identity,), True, ('RUB',), ('RUB',),
                                   source_identity=identity, expected_coordinates=(grain,))
    assessment = Assessment('complete', expected=('numeric',), observed=('numeric',),
                            qualifications={'identified'}, coverage=coverage)
    rows = ({'subject': '01', 'metric': 'balance', 'period': DAY, 'perimeter': 'resident', 'value': Decimal('12.50')},)
    dataset = SourceDataset(SOURCE, rows, {'unit': 'RUB'}, ISSUE, lineage=(identity,), assessment=assessment, source_uses=(use,))
    row = HistoryRow(rows[0])
    row_coordinate = observation_key(row.value)
    certificate = ValidationCertificate(dataset_content_identity(dataset), 'fixture.rule', 'fixture.method',
        'fixture.build', SOURCE, ISSUE, (identity,), (row_coordinate,), assessment,
        row_identities=((row_coordinate, row.identity),), semantics_identity=fingerprint(dataset.semantics))
    revision = PublicationRevision(SOURCE, ISSUE, 'revision-1', 'main', 'observation-1')
    member = HistoryMember(dataset.identity, SOURCE, ISSUE, (row_coordinate,), (certificate.identity,),
                            ('main',), revision, assessment)
    candidate = HistoryCandidate(member.identity, row_coordinate, row.identity, 0)
    decision = RevisionDecision(row_coordinate, (candidate.identity,), representative=candidate.identity)
    expectation = HistoryExpectation(SOURCE, ISSUE, 'main', 'revision-1', (row_coordinate,))
    limits = HistoryLimits(max_members=10, max_candidates=100, max_payload_bytes=65536,
                            max_witnesses=100, max_coordinates=100, max_encoded_bytes=131072)
    membership = HistoryMembership(HISTORY_SCHEMA, (member,), (row,), (candidate,), (row_coordinate,),
        (decision,), fingerprint(dataset.semantics), expectations=(expectation,),
        eligible_candidates=(candidate.identity,), limits=limits)
    checkpoint = StateProjectionCheckpoint('fixture-stream', 1, observed_tail=1)
    key = SourceStateKey(SOURCE, ISSUE, 'main')
    state_observation = SourceObservation(key, 'observation-1', NOW, 'fixture-observation-scope',
        fingerprint(fetch), identity, retained_reference=material_ref, sequence=1)
    output = AcceptedUseSummary('accepted-value-1', dataset.identity, 'observations', 'command.fixture.interpret',
        fingerprint(('fixture-method',)), NOW, 1, source_link_count=1, retained_reference=material_ref, persistent=True,
        assessment_complete=assessment.complete, certificate_count=1)
    source_link = SourceLink('accepted-value-1', 'link-1', key, fingerprint(use), 1, fingerprint(coordinate))
    requirement = ProcessingRequirement('observations', basis_identity=output.basis_identity, persistent=True)
    goal = ProcessingGoal(key, (requirement,))
    availability = ReferenceAvailability(fingerprint(material_ref), NOW, 'available')
    process = ProcessingDecision(key, 'observations', 'reuse', ('retained_output_matches',),
                                  output.basis_identity, material_ref)
    fact = JournalFact(1, 'fixture.observed', 'run-1', 'root', 'command.fixture.interpret', 'dataset',
        'physical-1', 'attempt-1', {'accepted_value_id': 'accepted-value-1', 'data_stage': 'observations'}, NOW, 'fixture-stream')
    source_query = SourceQuery(includes=(SOURCE,))
    source_selection = SourceSelection(source_query, 'catalog-fixture', (SOURCE,))
    selection = SelectionReport('query-fixture', 'catalog-fixture', requested=(ISSUE,), observed=(ISSUE,),
                                  selected=(ISSUE,), membership_closed=True, assessment=assessment)
    choice = SubjectChoice(subject.namespace, subject.id, 'Selected region')
    asset = PublicationAsset(SOURCE, ISSUE, 'main', request.url, 'json')
    dimension = CoverageDimension('subject', ('01',), ('01',), ('01',), ('01',), ('01',))
    snapshot_coverage = SnapshotCoverage('complete', 'One selected source member.', (dimension,))
    selected_coverage = SelectedScopeCoverage(dataset.identity, fingerprint(source_query), ('01',), ('01',), (), assessment)
    time_series = TimeSeries({'subject': '01', 'metric': 'balance'}, (DAY,), (Decimal('12.50'),),
                             'RUB', 'daily', 'stock', lineage=(identity,), assessment=assessment, source_uses=(use,))
    adjustment = AdjustmentDiagnostics(fingerprint(time_series), {'periods_preserved': True}, assessment=assessment)
    xlsx, cell, sheet, cells, dbf_header, dbf_field, dbf_record, dbf = physical_fixtures()
    selected_cells = SelectedWorkbookCells((sheet,), xlsx.identity,
        tuple(item.name for item in cells.sheets), 'fixture.values_only')
    block = DocumentBlock(0, 'paragraph', text='Balance: 12.50 RUB', page=1, locator='page:1')
    document_material = Material(b'Balance: 12.50 RUB', 'text/plain', SOURCE)
    document = DocumentStructure('text', (block,), document_material.identity)
    context_field = ContextField('int', required=True, minimum=0)
    error_ref = ErrorRef('fixture.validation')
    error_definition = ErrorDefinition(error_ref.code, ErrorCategory.VALIDATION, 'Validation failed',
        'The source observation count is outside the admitted range.', 'fixture.validation', {'count': context_field})
    location = DiagnosticLocation(action_id='command.fixture.interpret', run_id='run-1', scope_id='root',
                                  task_id='root', attempt_id='attempt-1', physical_work_id='physical-1', stage='validation')
    safe_cause = SafeCauseSnapshot('ValueError', 'stratbox.sdk.readiness:preflight')
    diagnostic = Diagnostic(error_ref.code, location, context={'count': 1},
        safe_message=error_definition.description, diagnostic_id='fixture-diagnostic-1', safe_cause=safe_cause)
    dbf_override = DBFEncodingOverride(SOURCE, ISSUE, 'values.dbf', 'cp866', 'reviewed publication encoding')
    inventory_member = ArchiveInventoryMember('values.json', identity.size, kind='file', identity=identity)
    archive_buffer = BytesIO()
    with ZipFile(archive_buffer, 'w', ZIP_DEFLATED) as archive:
        archive.writestr('values.json', material.data)
    accepted_ref = AcceptedUseRef('fixture-stream', 'accepted-value-1', dataset.identity)
    dependency_ref = AcceptedUseRef('fixture-stream', 'accepted-input-1', identity.sha256)
    dependency = DependencyEdge(accepted_ref, dependency_ref)
    values = (
        ObjectRef('accepted.record', 1, identity.sha256, identity.size, 'fixture-stream'),
        accepted_ref, AuthorityQuery('source_use', fingerprint(use), accepted_ref, coordinate),
        AuthorityDecision('authorized', (accepted_ref,), 'Exact fixture authority.'),
        dependency, DependencyPage('fixture-stream', (dependency,), None, 1, 1, 512),
        error_ref, context_field, error_definition, DiagnosticContract((error_ref,), dynamic_actions=('command.fixture.interpret',)),
        diagnostic, location, safe_cause,
        ArchiveMemberSelection(names=('values.json',), allow_empty=False), inventory_member,
        ArchiveInventory(ByteIdentity.of(archive_buffer.getvalue()), 'zip', (inventory_member,)),
        ProcessingFinding('source_numeric_checked', 'information', 1, 'One exact numeric observation was checked.', ('12.50',)),
        grain, coverage, assessment, UpdateAssessment('unchanged', 'exact_content_identity', predecessor=identity.sha256, candidate=identity.sha256),
        FormulaSpec('balance * factor', {'balance': 'balance', 'factor': 'conversion_factor'}, 'converted_balance', 'RUB'),
        selected_coverage, dimension, snapshot_coverage,
        dataset, IntegratedDataset(SOURCE, rows, {'unit': 'RUB'}, ISSUE, source_uses=(use,)),
        DerivedDataset(SOURCE, ({**rows[0], 'value': Decimal('25.00')},), {'unit': 'RUB'}, ISSUE, lineage=(dataset.identity,)),
        SnapshotRef('snapshot-1', 'datasets', dataset.identity, 'fixture-store'),
        dbf_header, dbf_override, DBFPreservationPolicy(overrides=(dbf_override,)), dbf, dbf_field, dbf_record,
        membership, certificate, revision, limits, member, row, candidate, expectation, decision,
        RevisionDecisions((decision,), limits),
        RevisionPolicy(expected_members=(expectation,), limits=limits),
        fact, JournalPage('fixture-stream', 0, 1, (fact,), 1), JournalCheckpoint('fixture-stream', 0, 0, 1, {'source-state': 1}),
        request, fetch, BoundFetchEvidence(request_identity(request), NOW, 200, identity,
            logical_target_identity=identity.sha256, actual_target_identity=identity.sha256,
            route_kind='direct', route_policy_identity=identity.sha256, resource_identity=identity.sha256,
            effective_headers_identity=identity.sha256), read, RetainedRepresentation(material_ref, representation_identity(request), {'etag': 'fixture-1'}, NOW,
            request_identity=request_identity(request), evidence=fetch),
        claim, IdentifiedMaterial(material, claim, assessment=assessment, source_uses=(use,)), material, material_ref,
        NamedEffectIntent('copy', 'fixture-store', 'exports/value.json', identity, source=material_ref.location),
        NamedMaterialReceipt('exports/value.json', identity, 'fixture-store'),
        MaterialInspection(identity, 'json', material.media_type, qualifications={'identified'}),
        subject, metric, period, observation,
        WorkbookEvidence(xlsx, cells), JsonEvidence(material, {'value': Decimal('12.50')}, tokens={('value',): '12.50'}),
        DocumentEvidence(document_material, document), TableEvidenceSet((sheet,), xlsx, SOURCE, ISSUE),
        block, document, ConvertedMaterial(Material(b'value\n12.50\n', 'text/csv', SOURCE), xlsx.identity, 'fixture-converter'),
        requirement, goal, ProcessingBasis({'observations': output.basis_identity}, input_identity=identity.sha256),
        availability, ProcessingPolicy(max_observation_age_seconds=60, availability=(availability,)), process,
        ProcessingAssessment(goal.identity, NOW, (process,), checkpoint),
        key, state_observation, output, source_link, checkpoint, SourceStateQuery((key,), 'fixture-stream'),
        SourceStateReadBudget(), SourceStatePage((key,), checkpoint, (output,), (source_link,), (state_observation,)),
        View(dataset, {'columns': ('subject', 'value')}, source_uses=(use,), assessment=assessment),
        EncodedProduct(b'value\n12.50\n', 'text/csv', lineage=(identity,), source_uses=(use,), assessment=assessment),
        asset, PublicationListing('fixture', (asset,), assessment), AssetSelection((asset,), assessment),
        source_query, source_selection, IssueQuery(mode='exact', issues=(ISSUE,), source_ids=(SOURCE,)), selection,
        choice, ObservationQuery(subjects=(choice,), metrics=('balance',)),
        MemberOutcome(SOURCE + ':' + ISSUE, 0, 'succeeded', available_stages=('observations',), references=(material_ref,)),
        coordinate, use, ValueContext((use,)), time_series, adjustment,
        PeriodConversion('quarterly', 'sum', last=date(2020, 3, 31)),
        PeriodValue(date(2020, 1, 1), date(2020, 3, 31), None,
                    (date(2020, 1, 31), date(2020, 2, 29), date(2020, 3, 31)), (date(2020, 2, 29),)),
        TimeSeriesAdjustment(fingerprint(time_series), time_series, time_series, 'identity_check', adjustment, assessment),
        cell, sheet, cells, selected_cells, identity, payload, receipt, AcquiredSource(payload, receipt), used,
        StoredBytesReceipt(material_ref.location, identity, 'stored', 'atomic_create', 'filestore', store_scope='fixture-store'),
        MaterialReference(material_ref.location, 'filestore', identity, material.media_type, SOURCE, store_scope='fixture-store'),
        PublicationReceipt('fixture-owner', 'fixture-destination', 'release-1', 'transition-1', identity, 'confirmed'),
    )
    return {type(value).__semantic_type_id__: value for value in values}


def lifecycle_fixtures(samples):
    """Authored candidates preserve scope, cuts, proof and exact occurrences.

    Portable reconstruction preserves these descriptions. It grants no ledger
    authority to the fixture's candidate claims or manually authored reports.
    """
    from stratbox.shared.data.expectations import (
        MemberKey, AlternativeGroup, CoverageObservation, ExpectationSet, FulfillmentRecord, evaluate_coverage,
    )
    from stratbox.shared.time.calendars import (
        CalendarSegment, CalendarException, CalendarRule, enumerate_expectations,
    )
    from stratbox.shared.data.qualifications import (
        ScopeRef, RuleRef, RuleDefinition, QualificationSubject, QualificationClaim,
        QualificationRequirement, QualificationFinding, QualificationAssessment,
        OperandSemantics, OperandRole, RatioSignature,
    )
    from stratbox.shared.data.processing.basis import BasisKey, BasisUse, BasisManifest
    from stratbox.shared.data.processing.contracts import ProcessingRoute
    from stratbox.shared.data.history.models import RevisionChronology
    from stratbox.shared.data.history.policy import RevisionRule
    from stratbox.shared.data.publications import PublicationObservation
    from stratbox.shared.data.lifecycle import (
        KnowledgeCut, BasisQuery, BasisUseRecord, BasisPage, ChangeObservation,
        ChangeQuery, ChangeRecord, ChangePage, CurrentnessRequest,
        CurrentnessAssessment, ImpactRequest, ImpactMember, ImpactAssessment, QualificationPage,
    )
    accepted = samples['data.accepted_use_ref']
    scope = ScopeRef('series', SOURCE, ('balance:01',))
    proof = ObjectRef('qualification.evidence', 1, ByteIdentity.of(b'checked').sha256,
        len(b'checked'), accepted.stream_id)
    rule_ref = RuleRef('fixture.valid_observations', fingerprint(('fixture.rule', SOURCE)))
    rule = RuleDefinition(rule_ref, 'valid_observations', scope,
        ('command.fixture.interpret',), ('qualification.evidence',))
    subject = QualificationSubject(accepted.value_identity, accepted_use=accepted)
    claim = QualificationClaim('valid_observations', subject, scope, rule_ref,
        fingerprint(('fixture.actual_basis',)), 'pass', proof)
    requirement = QualificationRequirement('valid_observations', scope, rule_ref)
    finding = QualificationFinding('unit', 'pass', 'fixture.unit_checked')
    assessment = QualificationAssessment('fixture.compare', scope,
        (accepted.value_identity,), 'pass', (finding,))
    operand = OperandSemantics(metric='balance', quantity_kind='stock', unit='RUB',
        scale=Decimal('1'), period=PeriodRef('as_of', as_of=DAY),
        subject_namespace='fixture.region', subject='01', dimensions={'currency': 'RUB'},
        perimeter='resident', definition_identity=rule_ref.identity,
        methodology_identity='fixture.methodology', reference_identity='fixture.reference',
        value_status='reported', coverage_status='complete')
    basis_key = BasisKey('method', 'fixture.interpret')
    use = BasisUse('method', basis_key, 'fixture.method.identity', 'interpretation',
        scope, proof_ref=proof)
    manifest = BasisManifest((use,), build_identity='fixture.build')
    route = ProcessingRoute('command.fixture.interpret', 'observations', 'dataset',
        input_ports=('material',), input_stages=('original',),
        entrance='original', cost=1, work_kind='interpret')
    first = MemberKey('coordinate', SOURCE, (('subject', '01'), ('metric', 'balance')))
    second = MemberKey('coordinate', SOURCE, (('subject', '02'), ('metric', 'balance')))
    third = MemberKey('coordinate', SOURCE, (('subject', '03'), ('metric', 'balance')))
    alternative = AlternativeGroup('fixture.alternative', (second, third))
    expectation = ExpectationSet(SOURCE, 'fixture.expectation.basis',
        required=(first,), alternatives=(alternative,), closed=True)
    coverage = evaluate_coverage(expectation, (first, second), phase='accepted',
        observation_closed=True)
    witnessed = CoverageObservation((first, second), closed=True)
    fulfilled = FulfillmentRecord('run-1', 'root', 'command.fixture.interpret', 'balance',
        'accepted', expectation.basis_identity, expectation.identity, 'report',
        'assessed', 'complete', 'allowed', coverage, (accepted,), 'succeeded')
    segment = CalendarSegment(DAY, DAY + timedelta(days=1), 'day',
        due_after_days=0, evidence_ref='controlled-calendar-fixture')
    exception = CalendarException(DAY, 'include', 'controlled-calendar-fixture')
    calendar = CalendarRule('fixture.calendar', SOURCE, (segment,),
        status='qualified', evidence_ref='controlled-calendar-fixture')
    calendar_expectation = enumerate_expectations(calendar, DAY, DAY,
        evaluated_at=NOW)
    cut = KnowledgeCut(accepted.stream_id, 10, 0)
    basis_record = BasisUseRecord(accepted, use, 1, 0)
    basis_page = BasisPage((basis_record,), cut, None, 1, 512)
    successor = type(accepted)(accepted.stream_id, 'fixture.successor',
        fingerprint(('fixture.successor.value', SOURCE)))
    change = ChangeObservation('fixture.result.superseded', 'result_superseded',
        BasisKey('data', accepted.accepted_value_id), scope,
        accepted.value_identity, successor.value_identity, successor,
        NOW, 'fixture.relation.rule', replacement=successor, previous_evidence=accepted)
    change_proof = ObjectRef('lifecycle.change', 1, ByteIdentity.of(b'changed').sha256,
        len(b'changed'), accepted.stream_id)
    change_record = ChangeRecord(change, 2, change_proof)
    change_page = ChangePage((change_record,), cut, None, 1, 512)
    currentness = CurrentnessAssessment(accepted, 'superseded', cut, NOW, scope,
        'latest', reasons=('fixture.exact_successor',), complete=True, scanned=1,
        successor=successor)
    impact = ImpactMember(accepted, 'affected', 0, 'fixture.consumed_method')
    values = (
        scope, rule_ref, rule, subject, claim, requirement, finding, assessment,
        operand, basis_key, use, manifest, route, first, alternative, expectation,
        OperandRole('balance', 'stock', 'RUB'),
        RatioSignature('fixture.balance_per_subject', OperandRole('balance', 'stock', 'RUB'),
            OperandRole('subjects', 'count', 'person'), 'RUB/person'),
        coverage.counts, coverage, witnessed, fulfilled, segment, exception, calendar,
        calendar_expectation.issues[0], calendar_expectation, cut,
        BasisQuery(subject_key=basis_key, scope=scope, cut=cut), basis_record, basis_page,
        change, ChangeQuery(basis_key, cut=cut), change_record, change_page,
        CurrentnessRequest(accepted, scope, cut, NOW, policy='pinned', required_basis=(use,)),
        currentness, ImpactRequest(change.change_id, cut), impact,
        ImpactAssessment(change.change_id, cut, (impact,), True, None, 1),
        RevisionChronology('fixture.revision.rule', 'controlled-publication-fixture',
            published_at=DAY, observed_at=NOW, known_at=cut, order=1),
        RevisionRule('fixture.revision.rule', SOURCE, ordering='explicit',
            status='qualified', evidence_ref='controlled-publication-fixture'),
        PublicationObservation('fixture.listing.scope', (SOURCE,), NOW,
            'controlled-publication-fixture', closed=True,
            valid_until=NOW + timedelta(hours=1), date_from=DAY, date_to=DAY),
        QualificationPage(accepted, (claim,), cut, None, 1, 512),
    )
    return {type(value).__semantic_type_id__: value for value in values}


def space_fixtures():
    from stratbox.shared.data.space.inventory import InventoryCandidate
    local = InventoryCandidate('fns.sme', 'statistics', '2026-04-10', 'records', 'key', 'a' * 64, 32, 'ready')
    from stratbox.shared.data.space.goals import GoalSpec, ScopeSpec, RunPolicy
    from stratbox.shared.data.space.source_profiles import SourceProfile
    from stratbox.shared.data.space.pins import MemberPin
    from stratbox.shared.data.space.universe import SliceQuery, UniversePin, UniverseSlice

    pin = UniversePin('space', 's' + 'a' * 32, 'b' * 64, 'c' * 64, 'integration', 'region')
    query = SliceQuery(entities=('A',), statuses=('accepted',), page_size=10)
    page = UniverseSlice(pin.snapshot_id, pin.content_sha256, {'scope': 'region'},
                         ({'status': 'accepted'},), '', query, 'd' * 64, pin.space_id)
    member = MemberPin('space', 'records/scope/r000001/b000001/table/part.csv',
                       'records', 'source', '1' * 64, 17)
    scope = ScopeSpec(('2024',))
    goal = GoalSpec('regions', 'rosstat.population', 'records', scope, select=('regions',))
    policy = RunPolicy('offline', 'offline', 'missing')
    profile = SourceProfile('population', table='regions')
    return {value.__semantic_type_id__: value for value in (
        pin, query, page, member, scope, goal, policy, profile, local)}


def statistical_fixtures():
    from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalCoverage, StatisticalTable
    from stratbox.shared.data.harmonisation.proof import PropertyReceipt
    from stratbox.shared.data.harmonisation.selection import StatisticalSelection
    from stratbox.shared.data.harmonisation.specs import IndicatorSpec, MemberSpec, FieldBinding, ExtractionSpec, RuleSpec

    titles = {'ru': 'ru-title', 'en': 'Number of units'}
    concept = IndicatorSpec('sample.count', 'sample', 'counted', 'Units in scope', 'all units', 'stock',
        'as_of', 'monthly', 'unit', 1, 'disjoint_only', titles, titles, titles)
    member = MemberSpec(concept.id, {}, titles, titles)
    binding = FieldBinding('sample.source', 'main', 's1', 'flat', 'amount', 'unit', 1, concept.id, 'counted')
    extraction = ExtractionSpec('table', {'n': 'amount'})
    rule = RuleSpec('sample.role', 'role', 'identify', binding.series)
    selection = StatisticalSelection((concept.id,), properties=('role',))
    profile = RecordProfile('sample.native', 'native', 's1', ('area', 'amount'), ('area',), ('amount',),
                            'explicit', ('issue',), 'table', 'table', 'projection', ('source',))
    coverage = StatisticalCoverage('all', ('A',), ('A',))
    row = {'area': 'A', 'value': 12, 'raw_token': '12', 'unit': 'unit', 'scale': 1,
           'value_status': 'reported', 'period': date(2026, 9, 1), 'evidence_ref': 'A:n'}
    table = StatisticalTable('native', binding.series, '2026-09', 'a', 'table', (row,), ('area',), coverage,
                             origin='observed', method='extract', definition=concept.definition_id)
    receipt = PropertyReceipt(table.identity, coverage.scope, 'role', rule.identity, concept.definition_id,
                              coverage.identity, exact_fingerprint(('amount',)))
    return {value.__semantic_type_id__: value for value in (
        concept, member, binding, extraction, rule, selection, profile, coverage, table, receipt)}


SAMPLES = standard_fixtures()
SAMPLES.update(space_fixtures())
LIFECYCLE_SAMPLES = lifecycle_fixtures(SAMPLES)
LIFECYCLE_SAMPLES.update(statistical_fixtures())
SAMPLES.update(LIFECYCLE_SAMPLES)
from product_lifecycle_fixtures import product_lifecycle_fixtures
PRODUCT_LIFECYCLE_SAMPLES = product_lifecycle_fixtures()
SAMPLES.update(PRODUCT_LIFECYCLE_SAMPLES)
LIFECYCLE_SAMPLES.update(PRODUCT_LIFECYCLE_SAMPLES)


def test_fixture_matrix_exactly_matches_the_standard_portable_registry():
    registry = standard_type_registry()
    assert set(SAMPLES) == set(registry.by_id)
    assert {type(value) for value in SAMPLES.values()} == set(registry.by_class)


@pytest.mark.parametrize('type_id', tuple(sorted(SAMPLES)))
def test_every_standard_portable_type_preserves_constructor_semantics_and_exact_identity(type_id):
    value = SAMPLES[type_id]
    registry = standard_type_registry()
    assert type(value) is registry.by_id[type_id].cls
    encoded = canonical_tree(value)
    validated = validate_portable_tree(encoded)
    wire = json.dumps(validated, ensure_ascii=True, separators=(',', ':'), allow_nan=False)
    decoded = json.loads(wire)
    restored = restore_tree(validate_portable_tree(decoded))
    assert type(restored) is type(value)
    assert exact_fingerprint(restored) == exact_fingerprint(value)
    assert canonical_tree(restored) == encoded


@pytest.mark.parametrize('type_id', tuple(sorted(LIFECYCLE_SAMPLES)))
def test_lifecycle_type_epoch_and_exact_field_set_refuse_incompatible_values(type_id):
    value = LIFECYCLE_SAMPLES[type_id]
    encoded = canonical_tree(value)
    foreign_epoch = {**encoded, 'value': {**encoded['value'], 'schema': encoded['value']['schema'] + 1}}
    foreign_fields = {**encoded, 'value': {**encoded['value'],
        'fields': {**encoded['value']['fields'], 'undeclared_authority': True}}}
    for candidate in (foreign_epoch, foreign_fields):
        for decoder in (validate_portable_tree, restore_tree):
            with pytest.raises(CodecError):
                decoder(candidate)

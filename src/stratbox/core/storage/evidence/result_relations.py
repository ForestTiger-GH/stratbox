"""Qualified exact scientific-result relations in the canonical ledger.

This is a relation between accepted computations, independent of publication,
delivery or product editioning. Unknown scientific slots are refused.
"""
from __future__ import annotations

from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime
import json

from stratbox.core.storage.evidence.objects import decode
from stratbox.core.storage.evidence.payloads import decoded_size, read_payload
from stratbox.core.storage.evidence.proofs import expand_record
from stratbox.core.storage.evidence.source_changes import _authority
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset, DerivedDataset
from stratbox.shared.data.lifecycle import ChangeObservation, CurrentnessRequest
from stratbox.shared.data.processing.basis import BasisManifest, BasisKey
from stratbox.shared.data.qualifications import operand_semantics, QualificationAssessment
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError


_VALUE_FIELDS=frozenset({'value','value_status','raw_value','raw_token','evidence_ref','annotations','lineage',
    'baseline_value','baseline_evidence_ref','baseline_annotations','denominator_value',
    'denominator_evidence_ref','denominator_annotations','cumulative_evidence_ref',
    'preceding_cumulative_evidence_ref','comparison_status','coverage_status'})
_SEMANTIC_PROOFS=frozenset({'applicability','applicability_outcome','assumptions','lineage'})
_EXACT_INTENT=frozenset({'selection','revision_policy','calendar'})
_SCIENCE_TYPES={SourceDataset,DerivedDataset}


def _refuse():
    raise StratboxValueError('evidence.authority_query_invalid')


def _payload(reference,meter):
    # Charge restored bytes as well as every physical proof traversal. A small
    # compressed body cannot defeat the aggregate restored-value allowance.
    size=decoded_size(reference,meter)
    meter.spend(size)
    return read_payload(reference,meter,max_bytes=size)


def _record(journal,reference,meter,*,historical=False):
    if not isinstance(reference,AcceptedUseRef) or reference.stream_id!=journal.stream_id:
        raise StratboxValueError('evidence.accepted_use_invalid')
    key=(reference,historical)
    if key in meter.result_records:return meter.result_records[key]
    meter.scan()
    row=journal._accepted_row(reference,allow_retired=historical)
    root=decode(row[4]);compact=meter.get(root)
    if compact.get('accepted_use_ref')!=reference:_refuse()
    record=expand_record(journal._public_record(compact),meter,max_bytes=meter.remaining)
    result=(row,compact,record,root)
    meter.result_records[key]=result
    return result


def _scientific_slot(value,meter):
    if type(value) not in _SCIENCE_TYPES or not value.source_id or not value.issue_id or not 1<=len(value.rows)<=100000:
        _refuse()
    meter.scan(len(value.rows))
    slots=[]
    for row in value.rows:
        facts={**value.semantics,**row}
        for left,right in (('measure_kind','quantity_kind'),('basis','value_basis'),
                ('definition_identity','definition_id')):
            if facts.get(left) is not None and facts.get(right) is not None and facts[left]!=facts[right]:_refuse()
        dimensions=facts.get('dimensions')
        if dimensions is not None:
            if not isinstance(dimensions,Mapping):
                try:
                    pairs=tuple(dimensions);dimensions=dict(pairs)
                    if len(pairs)!=len(dimensions):_refuse()
                except (TypeError,ValueError):_refuse()
            if any(not isinstance(key,str) or not key or item is None for key,item in dimensions.items()):_refuse()
            for axis in ('legal_kind','currency','portfolio','activity','bank','sex','age'):
                if axis in dimensions and axis in facts and dimensions[axis]!=facts[axis]:_refuse()
        semantic=operand_semantics(row,value.semantics)
        required=('metric','quantity_kind','unit','scale','period','frequency','basis','subject_namespace',
            'subject','dimensions','perimeter','definition_identity','methodology_identity','reference_identity')
        if any(getattr(semantic,name) is None for name in required):_refuse()
        if facts.get('period_kind') is not None and facts['period_kind']!=semantic.period.kind:_refuse()
        if semantic.period.kind=='interval':
            for name,point in (('period_start',semantic.period.start),('period_end',semantic.period.end)):
                if facts.get(name) is not None and str(facts[name])!=point.isoformat():_refuse()
            declared={key:item for key,item in facts.items() if key not in {'period_start','period_end'}}
            labelled=operand_semantics(declared).period
            if labelled is not None and labelled!=semantic.period:_refuse()
        elif facts.get('period_start') is not None or facts.get('period_end') is not None:_refuse()
        meaning=replace(semantic,value_status=None,coverage_status=None,assumptions=())
        # Keep additional coordinates conservative. Known value/provenance
        # fields are excluded explicitly; arbitrary unfamiliar axes remain.
        extra={key:item for key,item in row.items() if key not in _VALUE_FIELDS}
        slots.append(fingerprint((meaning,extra)))
    if len(set(slots))!=len(slots):_refuse()
    extra_semantics={key:item for key,item in value.semantics.items() if key not in _SEMANTIC_PROOFS}
    return fingerprint((type(value).__semantic_type_id__,value.source_id,value.issue_id,
        tuple(sorted(slots)),extra_semantics))


@dataclass(frozen=True,slots=True)
class ScientificWitness:
    reference: AcceptedUseRef
    row: tuple
    compact: object
    record: object
    body: SourceDataset
    claims: tuple
    slot: str
    root: object


def scientific_witness(journal,reference,meter,*,historical=False,scope=None,rule_identity=None):
    row,compact,record,root=_record(journal,reference,meter,historical=historical)
    cached=meter.result_records.get(('science',reference,historical))
    if cached is None:
        payload=record.get('value_payload_ref')
        if payload is None:_refuse()
        body=_payload(payload,meter)
        if fingerprint(body)!=reference.value_identity or type(body) not in _SCIENCE_TYPES:_refuse()
        if (record.get('value_kind')!=type(body).__module__+':'+type(body).__qualname__
                or record.get('source_id')!=body.source_id or record.get('issue_id')!=body.issue_id):_refuse()
        slot=_scientific_slot(body,meter)
        trusted=set(record.get('trusted_validation_certificates',()))
        from stratbox.shared.data.history import verify_history_certificates
        membership=bool(body.validation_certificates) and verify_history_certificates(body,
            lambda certificate:fingerprint(certificate) in trusted and _authority(journal,reference,compact,
                'validation_certificate',fingerprint(certificate),meter,retired=bool(row[5])))
        derived=(type(body) is DerivedDataset and body.semantics.get('applicability_profile')=='scientific'
            and bool(body.semantics.get('applicability')) and all(isinstance(item,QualificationAssessment)
                and item.outcome=='pass' for item in body.semantics['applicability']))
        kinds={'valid_observations'} if membership else {'scientific_derivation','calculation_applicability'} if derived else set()
        if not kinds:_refuse()
        claims=[]
        for claim in record.get('qualification_claims',()):
            if claim.kind not in kinds:continue
            if (claim.outcome!='pass' or claim.subject.accepted_use!=reference or claim.proof_ref is None
                    or claim.subject.value_identity!=reference.value_identity
                    or claim.scope.kind!='source' or claim.scope.key!=body.source_id):continue
            if not _authority(journal,reference,compact,'qualification_claim',fingerprint(claim),meter,
                    retired=bool(row[5])):continue
            if claim.proof_ref.kind not in {'value.canonical','value.manifest'}:continue
            proof=_payload(claim.proof_ref,meter)
            basis=proof.get('basis') if isinstance(proof,Mapping) else None
            if (not isinstance(basis,BasisManifest) or basis.identity!=claim.basis_identity
                    or basis.identity!=record.get('basis_manifest_identity')
                    or proof.get('subject_identity')!=reference.value_identity
                    or proof.get('output_name')!=record.get('output_name') or proof.get('rule')!=claim.rule
                    or proof.get('scope')!=claim.scope
                    or fingerprint(proof.get('producer'))!=record.get('producer_method_identity')
                    or tuple(proof.get('input_uses',()))!=tuple(record.get('dependency_uses',()))):continue
            claims.append(claim)
        qualified_scopes={claim.scope for claim in claims if kinds<=
            {item.kind for item in claims if item.scope==claim.scope}}
        claims=[claim for claim in claims if claim.scope in qualified_scopes]
        if not claims:_refuse()
        cached=ScientificWitness(reference,row,compact,record,body,tuple(claims),slot,root)
        meter.result_records[('science',reference,historical)]=cached
    claims=tuple(claim for claim in cached.claims if (scope is None or claim.scope==scope)
        and (rule_identity is None or claim.rule.identity==rule_identity))
    if not claims:_refuse()
    return replace(cached,claims=claims)


def _intent(record):
    basis=record.get('processing_basis')
    names=('producer_action_id','output_name','value_kind','source_id','issue_id','producer_target_identity')
    if (not isinstance(basis,tuple) or len(basis)!=3 or any(not isinstance(item,str) or not item for item in basis)
            or any(not isinstance(record.get(name),str) or not record[name] for name in names[:-1])):_refuse()
    bindings=tuple(sorted(fingerprint((use.kind,use.subject_key,use.role,use.relevant_scope,
        use.exact_identity if use.kind in _EXACT_INTENT else None))
        for use in record.get('basis_uses',()) if use.kind!='data'))
    return (*(record.get(name) for name in names),record.get('selection_identity'),basis[1],bindings)


def _control_bindings(journal,record,meter,*,historical):
    controls=[]
    for binding in record.get('input_bindings',()):
        reference=binding.get('accepted_use_ref')
        if reference is None:continue
        _,_,source,_=_record(journal,reference,meter,historical=historical)
        if (source.get('basis_role')=='control'
                and source.get('value_kind')=='stratbox.shared.data.materials.acquisition:RequestSpec'):
            controls.append((binding.get('input_name'),binding.get('field_path'),reference.value_identity))
    return tuple(sorted(controls))


def acceptance_clock(journal,witness,meter):
    raw=journal._db.execute('SELECT fact FROM acceptance_groups WHERE sequence=?',(witness.row[3],)).fetchone()
    if raw is None:_refuse()
    meter.spend(len(raw[0]));fact=json.loads(raw[0])
    if fact.get('sequence')!=witness.row[3] or fact.get('stream_id')!=journal.stream_id:_refuse()
    clock=datetime.fromisoformat(fact['occurred_at'])
    if clock.tzinfo is None or clock.utcoffset() is None:_refuse()
    return clock


def dependency_closure(journal,reference,meter,*,historical=False,forbidden=None):
    pending=deque((reference,));seen=set();roots=set()
    while pending:
        current=pending.popleft()
        if current in seen:continue
        if current==forbidden:_refuse()
        seen.add(current)
        _,_,record,root=_record(journal,current,meter,historical=historical);roots.add(root)
        dependencies=tuple(record.get('dependency_uses',()))
        edges=tuple(journal._db.execute('SELECT dependency FROM edges WHERE dependent=? ORDER BY dependency LIMIT ?',
            (current.accepted_value_id,meter.remaining_scans+1)))
        meter.scan(len(edges))
        if {item[0] for item in edges}!={item.accepted_value_id for item in dependencies}:_refuse()
        pending.extend(dependencies)
    return tuple(roots)


@dataclass(frozen=True,slots=True)
class ResultChangeWitness:
    roots: tuple
    previous: ScientificWitness
    candidate: ScientificWitness


def verify_result_change(journal,change,meter,*,historical=False,sequence=None):
    if (change.kind!='result_superseded' or change.previous_evidence is None or change.replacement!=change.evidence
            or change.previous_evidence==change.evidence or change.subject_key!=BasisKey('data',change.previous_evidence.accepted_value_id)
            or change.previous_identity!=change.previous_evidence.value_identity
            or change.candidate_identity!=change.evidence.value_identity or change.effective_at is not None):_refuse()
    previous=scientific_witness(journal,change.previous_evidence,meter,historical=historical,scope=change.scope)
    candidate=scientific_witness(journal,change.evidence,meter,historical=historical,scope=change.scope,
        rule_identity=change.rule_identity)
    if previous.slot!=candidate.slot or _intent(previous.record)!=_intent(candidate.record):_refuse()
    if _control_bindings(journal,previous.record,meter,historical=historical)!=_control_bindings(
            journal,candidate.record,meter,historical=historical):_refuse()
    if sequence is not None and (previous.row[3]>=sequence or candidate.row[3]>=sequence):_refuse()
    if change.observed_at<max(acceptance_clock(journal,previous,meter),acceptance_clock(journal,candidate,meter)):_refuse()
    roots=set(dependency_closure(journal,change.previous_evidence,meter,historical=historical))
    roots.update(dependency_closure(journal,change.evidence,meter,historical=historical,
        forbidden=change.previous_evidence))
    return ResultChangeWitness(tuple(roots),previous,candidate)


@dataclass(frozen=True,slots=True)
class ResultRelation:
    status: str | None = None
    successor: AcceptedUseRef | None = None
    changes: tuple = ()
    terminals: tuple = ()
    reachable: tuple = ()
    replaced: bool = False


def acyclic_relations(adjacency):
    """Linear validation also permits qualified forks and converging paths."""
    incoming={node:0 for node in adjacency}
    for targets in adjacency.values():
        for node in targets:incoming[node]=incoming.get(node,0)+1
    pending=deque(node for node,count in incoming.items() if count==0);visited=0
    while pending:
        node=pending.popleft();visited+=1
        for target in adjacency.get(node,()):
            incoming[target]-=1
            if incoming[target]==0:pending.append(target)
    return visited==len(incoming)


def relation_component(journal,reference,scope,cut,meter,*,evaluated_at=None):
    # The reverse covering index is a derivative of the canonical rows. An old
    # read-only checkpoint without it cannot silently perform a whole scan.
    if journal._db.execute("SELECT 1 FROM sqlite_master WHERE type='index' AND name='changes_result_incoming'").fetchone() is None:
        raise StratboxValueError('evidence.relation_index_unavailable')
    pending=deque((reference,));seen=set();adjacency={};events={};refs={reference.accepted_value_id:reference}
    while pending:
        current=pending.popleft()
        if current.accepted_value_id in seen:continue
        seen.add(current.accepted_value_id)
        for column,index in (('subject_key','changes_subject'),('evidence_id','changes_result_incoming')):
            rows=journal._db.execute('SELECT * FROM change_observations INDEXED BY '+index+
                ' WHERE subject_kind=? AND '+column+'=? AND sequence<=? ORDER BY sequence LIMIT ?',
                ('data',current.accepted_value_id,cut.sequence,meter.remaining_scans+1))
            for row in rows:
                meter.scan()
                record=journal._change_record(row,meter.remaining,objects=meter)
                change=record.change
                if change.kind!='result_superseded':continue
                overlap=change.scope.overlap_status(scope)
                if overlap=='disjoint':continue
                if overlap=='unknown':raise StratboxValueError('evidence.relation_scope_unproven')
                if evaluated_at is not None and change.observed_at>evaluated_at:
                    raise StratboxValueError('evidence.relation_clock_unproven')
                events[change.change_id]=change
                old,new=change.previous_evidence,change.replacement
                adjacency.setdefault(old.accepted_value_id,set()).add(new.accepted_value_id)
                refs[old.accepted_value_id]=old;refs[new.accepted_value_id]=new
                pending.extend((old,new))
    if not events:return ResultRelation()
    meter.scan(sum(len(targets) for targets in adjacency.values()))
    if not acyclic_relations(adjacency):return ResultRelation('cycle',changes=tuple(events))
    terminals=tuple(refs[node] for node in sorted(refs) if not adjacency.get(node))
    pending=deque((reference.accepted_value_id,));visited=set();reachable=set()
    while pending:
        node=pending.popleft()
        if node in visited:continue
        visited.add(node)
        if not adjacency.get(node):reachable.add(refs[node])
        else:pending.extend(adjacency[node])
    return ResultRelation('related',changes=tuple(events),terminals=terminals,
        reachable=tuple(sorted(reachable,key=lambda item:item.accepted_value_id)),
        replaced=bool(adjacency.get(reference.accepted_value_id)))


def validate_candidate(journal,change,meter):
    witness=verify_result_change(journal,change,meter)
    relation=relation_component(journal,change.evidence,change.scope,journal.knowledge_cut(),meter)
    if relation.status=='cycle' or relation.replaced:_refuse()
    # The NEW graph must be independently current at the same canonical cut.
    remaining=meter.remaining_scans
    if remaining<1 or meter.remaining<1:raise StratboxValueError('evidence.scan_limit')
    from datetime import timezone
    result=journal._currentness(CurrentnessRequest(change.evidence,change.scope,journal.knowledge_cut(),
        datetime.now(timezone.utc),max_scan=remaining,max_bytes=meter.remaining),_skip_own_relation=True)
    meter.scan(result.scanned);meter.spend(result.bytes_used)
    if not result.complete or result.status!='current':_refuse()
    # A reverse reachability check excludes cycles even when NEW was accepted
    # before OLD. Canonical acceptance order is not scientific revision order.
    return witness


def supersession_candidate(journal,previous,candidate,*,observed_at=None,max_scan=10000,max_bytes=4*1024**2):
    from stratbox.core.storage.evidence.lifecycle import _ReadBudget
    if (type(max_scan) is not int or not 1<=max_scan<=100000 or type(max_bytes) is not int
            or not 1<=max_bytes<=1024**3):raise StratboxValueError('evidence.query_invalid')
    with journal._lock:
        meter=_ReadBudget(journal.objects,max_bytes);meter.result_scan_limit=max_scan
        old=scientific_witness(journal,previous,meter)
        new=scientific_witness(journal,candidate,meter)
        pairs=tuple((a,b) for a in old.claims for b in new.claims if a.scope==b.scope and a.kind==b.kind)
        if not pairs:_refuse()
        _,claim=min(pairs,key=lambda pair:(pair[1].kind!='valid_observations',pair[1].kind,
            pair[1].rule.rule_id,pair[1].rule.identity))
        clock=max(acceptance_clock(journal,old,meter),acceptance_clock(journal,new,meter))
        when=clock if observed_at is None else observed_at
        identity=fingerprint(('qualified_result_supersession',previous,candidate,claim.scope,'latest',claim.rule))
        change=ChangeObservation('result-supersession:'+identity,'result_superseded',
            BasisKey('data',previous.accepted_value_id),claim.scope,previous.value_identity,candidate.value_identity,
            candidate,when,claim.rule.identity,replacement=candidate,previous_evidence=previous)
        validate_candidate(journal,change,meter)
        return change

"""Return separately proved release tables. No synthetic history key enters a date rule."""
from collections import defaultdict
from dataclasses import replace

from stratbox.domains.russia.fns.methods.alignment import evaluate
from stratbox.domains.russia.fns.methods.records import native
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history.ledger import history_for
from stratbox.shared.data.history.view import stable_semantics


def evaluate_history(dataset, properties, languages, use, *, full):
    ledger = history_for(dataset)
    rows = {item.identity: item.value for item in ledger.rows}
    members = {item.identity: item for item in ledger.members}
    by_member = defaultdict(list)
    for candidate in ledger.candidates:
        by_member[candidate.member_id].append(candidate)
    selected = {decision.representative for decision in ledger.revisions if decision.representative}
    releases, gaps, proofs, unresolved = [], [], [], []
    for key, candidates in sorted(by_member.items(), key=lambda pair: (members[pair[0]].issue_id, pair[0])):
        member = members[key]
        semantics = {**stable_semantics(dataset),
                     **dataset.semantics.get('source_issues', {}).get(member.content_identity, {})}
        ordered = sorted(candidates, key=lambda item: item.ordinal)
        cells = tuple(rows[item.row_identity] for item in ordered)
        piece = SourceDataset(member.source_id, cells, semantics, member.issue_id, (member.identity,))
        table = native(piece)
        # Revisions are selected per coordinate. An edition can contain both selected
        # and superseded rows. Keep every native value and qualify only representatives.
        alternatives = tuple((rows[item.row_identity]['metric'], rows[item.row_identity]['evidence_ref'])
                             for item in ordered if item.identity not in selected)
        if alternatives:
            table = replace(table, semantics=dict(table.semantics, revision_alternatives=alternatives))
        result = evaluate(table, properties, languages, use, full=full)
        releases.append(result['dataset'])
        proofs.extend(result['applications'])
        unresolved.extend(result['unresolved'])
        gaps.extend(result['gaps'])
        if alternatives:
            gaps.append('revision_alternative/' + key)
    if len({item.semantics.get('profile') for item in releases}) > 1:
        gaps.append('profile_break')
    signatures = {tuple(sorted({(r['member'], r['perimeter']) for r in item.rows})) for item in releases}
    proceedings = {release.issue for release in releases if any(
        row['member'].startswith('Y2') for row in release.rows)}
    if len(proceedings) > 1:
        # The source descriptions differ. The exact effective break is unproved.
        gaps.append('bankruptcy_status_continuity_unproved')
    if len(signatures) > 1:
        gaps.append('definition_or_scope_break')
    assessment = Assessment('partial' if gaps or unresolved else 'complete', tuple(gaps))
    return dict(dataset=tuple(releases), assessment=assessment, applications=tuple(proofs),
                gaps=tuple(gaps), unresolved=tuple(unresolved))

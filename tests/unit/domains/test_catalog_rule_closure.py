"""A passport cannot borrow another source's scientific authority."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import catalog_snapshot
from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.actions.catalog.validation import validate_domains
from stratbox.shared.data.qualifications import ScopeRef


def _validate_changed(domain, snapshot):
    validate_domains(snapshot.actions, DomainCatalog({domain.id: domain}), snapshot.errors)


def test_lifecycle_rejects_a_rule_retargeted_to_another_source():
    snapshot = catalog_snapshot()
    domain = snapshot.domains.domains['fns']
    source = domain.series['fns.sme']
    ref = source.lifecycle.qualification_rules[0]
    rules = {**domain.rules, ref.rule_id: replace(domain.rules[ref.rule_id],
        scope=ScopeRef('source', 'fns.1yur'))}
    with pytest.raises(ValueError, match='qualification.rule_unresolved'):
        _validate_changed(replace(domain, rules=rules), snapshot)


def test_lifecycle_cannot_hide_a_binding_scientific_rule():
    snapshot = catalog_snapshot()
    domain = snapshot.domains.domains['fns']
    source = domain.series['fns.sme']
    changed = replace(source, lifecycle=replace(source.lifecycle,
        qualification_rules=source.lifecycle.qualification_rules[1:]))
    with pytest.raises(ValueError, match='qualification.rule_unresolved'):
        _validate_changed(replace(domain, series={**domain.series, source.id: changed}), snapshot)


def test_series_cannot_redeclare_registered_feed_with_different_metadata():
    snapshot = catalog_snapshot()
    domain = snapshot.domains.domains['rosstat']
    source = next(record for record in domain.series.values()
        if getattr(record.publication, 'id', None) in domain.common['publications'])
    changed = replace(source, publication=replace(source.publication, title='Conflicting publisher title'))
    with pytest.raises(ValueError, match='catalog.feed_identity'):
        _validate_changed(replace(domain, series={**domain.series, source.id: changed}), snapshot)

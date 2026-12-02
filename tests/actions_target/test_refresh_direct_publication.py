"""Direct-source composition follows the same neutral descriptor as source check."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import DomainCatalog
from stratbox.actions.model import (
    CommandSpec, DomainSpec, MethodRef, PublicationSpec, SeriesSpec,
)
from stratbox.actions.plan import MapTask
from stratbox.actions.preparation import prepare
from stratbox.shared.data.publications import PublicationAsset, PublicationListing


def sources():
    method = CommandSpec(MethodRef('operator:neg'))
    publication = PublicationSpec('fixture.direct', landing_url='https://publisher.example/table.xlsx',
        formats=frozenset({'xlsx'}), delivery_mode='fixed_url')
    series = SeriesSpec(publication.id, publication, {}, {name: method for name in (
        'command.publication.scan', 'command.table.extract', 'command.table.interpret',
    )})
    return DomainCatalog({'fixture': DomainSpec('fixture', {}, {series.id: series})})


def test_fixed_url_without_legacy_kind_avoids_second_acquisition():
    plan = prepare('scenario.series.refresh', target='fixture.direct', domains=sources())
    assert not any(isinstance(task, MapTask) for task in plan.tasks)
    commands = [task.command.id for task in plan.tasks if hasattr(task, 'command')]
    assert commands.count('command.material.fetch') == 1
    assert 'command.workbook.decode' in commands
    assert 'command.publication.scan' not in commands


def test_explicit_listing_overrides_fixed_url_and_still_acquires_selected_assets():
    listing = PublicationListing('fixture', (PublicationAsset('fixture.direct', '2026-01-01',
        'main', 'https://publisher.example/edition.xlsx', 'xlsx'),))
    plan = prepare('scenario.series.refresh', target='fixture.direct', domains=sources(),
        inputs={'listing': listing})
    assert len([task for task in plan.tasks if isinstance(task, MapTask)]) == 2
    assert not any(task.command.id == 'command.material.fetch'
                   for task in plan.tasks if hasattr(task, 'command'))

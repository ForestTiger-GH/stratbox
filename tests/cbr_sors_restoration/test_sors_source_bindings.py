"""A selected declaration must determine exactly one SORS interpretation."""
from dataclasses import replace

import pytest

from stratbox.domains.russia.cbr.calculations.sors.inputs.bindings import bind_sources, resolve_source
from stratbox.domains.russia.cbr.series.corporate_lending._manifest import SERIES
from stratbox.shared.errors import StratboxValueError


def test_selected_meaning_is_the_authority():
    role = next(series for series in SERIES if series.id == 'cbr.corporate_lending.corp_debt_a')
    key = 'command.table.interpret'
    command = role.commands[key]
    updated = replace(command.settings.corporate, layout='selected')
    changed = replace(command, settings=replace(command.settings, corporate=updated))
    record = replace(role, commands={**role.commands, key: changed})
    selected = tuple(record if item is role else item for item in SERIES)
    assert bind_sources(selected)['01_02_A'] == updated
    assert bind_sources(SERIES)['01_02_A'] != updated
    with pytest.raises(StratboxValueError):
        bind_sources((*SERIES, role))
    with pytest.raises(StratboxValueError):
        bind_sources(tuple(item for item in SERIES if item is not role))
    with pytest.raises(StratboxValueError):
        resolve_source(object(), 'unknown')

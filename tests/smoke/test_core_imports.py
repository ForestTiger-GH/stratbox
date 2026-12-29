"""Final public owner metadata is importable without opening providers."""
import importlib


def test_core_imports():
    for module in (
        'stratbox', 'stratbox.sdk', 'stratbox.actions.catalog',
        'stratbox.actions.catalog.domains', 'stratbox.actions.preparation',
        'stratbox.core.execution', 'stratbox.core.observability',
        'stratbox.core.notifications', 'stratbox.core.storage.filestore',
        'stratbox.domains.russia.cbr.domain', 'stratbox.domains.russia.fns.domain',
        'stratbox.domains.russia.minfin.domain', 'stratbox.domains.russia.frank_rg.domain',
        'stratbox.domains.russia.rosstat.domain',
    ):
        importlib.import_module(module)

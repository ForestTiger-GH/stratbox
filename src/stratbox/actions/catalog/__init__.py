"""Standard definitions and direct static domain records."""
from stratbox.actions.catalog.definitions import ActionCatalog, standard_action_catalog
from stratbox.actions.catalog.domains import DomainCatalog, load_domains, DOMAINS

# Snapshot assembly is loaded on explicit preparation, not package import.
def catalog_snapshot(*args, **kwargs):
    from stratbox.actions.catalog.assembly import catalog_snapshot as assemble
    return assemble(*args, **kwargs)

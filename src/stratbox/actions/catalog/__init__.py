"""Standard definitions and direct static domain records."""
from .definitions import ActionCatalog, standard_action_catalog
from .domains import DomainCatalog, load_domains, DOMAINS

# Snapshot assembly is loaded on explicit preparation, not package import.
def catalog_snapshot(*args, **kwargs):
    from .assembly import catalog_snapshot as assemble
    return assemble(*args, **kwargs)

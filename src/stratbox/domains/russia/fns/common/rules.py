"""Only these dependencies participate in the FNS harmonisation graph."""
from stratbox.domains.russia.fns.common.indicators import LEGAL, SME
from stratbox.shared.data.harmonisation.specs import RuleSpec


GRAPH = {
    'role': (), 'dimensions': ('role',), 'indicator': ('role', 'dimensions'),
    'territory': (), 'quantity': ('indicator',), 'aligned_date': (),
    'names': ('indicator', 'dimensions'),
    'comparable': ('role', 'dimensions', 'indicator', 'territory', 'quantity', 'aligned_date', 'names'),
}
RULES = {series: {key: RuleSpec(series + '.' + key, key, 'fns.' + key + '.v1', series,
         prerequisites=parents, shape='dictionary' if key in ('names', 'territory') else 'column',
         output_kind='aligned' if key == 'comparable' else 'enriched', conflict_policy='unresolved')
         for key, parents in GRAPH.items()} for series in (LEGAL, SME)}

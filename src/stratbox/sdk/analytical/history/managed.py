"""Select managed historical source heads for requested periods."""
from datetime import date
from stratbox.sdk.space.planning.resolution import Policy, availability
from stratbox.sdk.space.intake.managed import _heads, intake


def history(space, tmp, task, options):
    """Bind latest heads by exact family/date and let discovery fill gaps."""
    from stratbox.sdk.analytical.history.naming import SOURCE
    from stratbox.sdk.analytical.history.naming import SOURCES
    sources = ({'escrow': SOURCE} if task == 'escrow_history' else
               {key: SOURCES[key] for key in options.get('series', SOURCES)})
    families, scans = {}, {}
    for family, target in sources.items():
        intake(space, target, scans)
        if Policy.for_source(space, target).refresh:
            continue
        families[family] = target
    groups = _heads(space, (space.routes.resolve(target).prefix for target in families.values()))
    first, last = str(options.get('date_from') or ''), str(options.get('date_to') or '9999-12-31')
    maps = {}
    for family, target in families.items():
        wanted = options.get('issues') or ()
        if isinstance(wanted, dict):
            wanted = wanted.get(family) or ()
        days = set(map(str, wanted))
        formats = ('.xlsx', '.html', '.htm') if target == SOURCE else ('.xlsx',)
        heads = {ref.metadata['issue']: ref for ref in groups[target] if ref.member.endswith(formats)}
        for day, ref in heads.items():
            if first <= day <= last and (not days or day in days):
                if not space.store.checked(ref.relative_path).is_file():
                    action = availability((space.store.probe(ref),), compute=True,
                                          policy=Policy.for_source(space, target))
                    if action == 'fetch':
                        continue
                maps.setdefault(family, {})[day] = ref
    if maps:
        options['original_inputs'] = maps['escrow'] if task == 'escrow_history' else maps
    return ()

"""Resolve reporting perimeters from the complete dated sector table."""
from stratbox.shared.reference.geography.regional import resolve_region


def territorial_roles(labels, day, *, source):
    """Only the sector layout identifies a parent, its autonomous areas and its remainder."""
    children = {'sb-ru:arkhangelsk': {'sb-ru:nenets'},
                'sb-ru:tyumen': {'sb-ru:khanty-mansi', 'sb-ru:yamal-nenets'}}
    matches = {label: resolve_region(label, source=source, as_of=day) for label in labels}
    observed = {m.geo_id for m in matches.values() if m.row_id}
    remainders = {m.geo_id for m in matches.values() if 'без ' in m.normalized_name
                  and resolve_region(m.raw_name, source=source, as_of=day, role='exclusive').row_id}
    for label, match in matches.items():
        if match.geo_id not in children:
            continue
        if 'без ' in match.normalized_name:
            yield label, 'exclusive'
        elif match.geo_id in remainders and children[match.geo_id] <= observed:
            yield label, 'inclusive'

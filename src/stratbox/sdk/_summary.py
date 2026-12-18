"""A compact projection of the obligations attached to a result."""


def fulfillment_summary(page: dict | None) -> dict | None:
    """Keep rule outcomes and exact identities without witness payloads or member examples."""
    if page is None:
        return None
    keys = ('run_id', 'scope_id', 'action_id', 'rule_id', 'phase', 'status', 'basis_identity', 'expectation_identity',
            'applicability', 'admission', 'reason_code', 'publication_ref')
    return {'availability': page.get('availability'), 'version': page.get('version'),
            'next_offset': page.get('next_offset'), 'next_cursor': page.get('next_cursor'),
            'publication_refs': page.get('publication_refs', []),
            'inventory_links': page.get('inventory_links', {}),
            'records': [{**{key: rule.get(key) for key in keys},
                         'counts': (rule.get('coverage') or {}).get('counts')}
                        for rule in page.get('records', ())]}

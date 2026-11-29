"""Explicitly author runtime fixtures under the current implementation build."""
from dataclasses import replace

from stratbox.actions.plan.seal import seal_plan
from stratbox.shared.build import implementation_identity


def authored_plan(draft):
    draft = replace(draft, build_identity=implementation_identity())
    try:
        return seal_plan(draft)
    except (ValueError, TypeError):
        # Deliberately invalid fixtures still reach the executor's bounded
        # structural/snapshot rejection boundary. Positive routes must seal.
        return draft

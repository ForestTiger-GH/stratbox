"""Projection of qualified transitions on one selected catalog."""
def transitions(snapshot, **filters):
    return snapshot.transitions.find(**filters)

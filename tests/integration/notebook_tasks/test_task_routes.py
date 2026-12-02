"""Full task metadata resolves independently of primitive command coverage."""
from importlib import import_module

from examples.notebook_tasks import FULL_TASK_ROUTES, ROLES


def test_full_task_routes_resolve_all_seven_reviewed_application_goals():
    assert set(FULL_TASK_ROUTES) == set(ROLES) and len(ROLES) == 7
    resolved = set()
    for role, routes in FULL_TASK_ROUTES.items():
        assert routes
        for locator in routes:
            module, _, name = locator.partition(':')
            function = getattr(import_module(module), name)
            assert callable(function)
            resolved.add(function)
        assert ROLES[role].original_status == 'reviewed_goal_primitive_entrance'
    assert len(resolved) == 8  # Frank has separate review and application duties.

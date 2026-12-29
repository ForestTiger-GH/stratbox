"""Make the selected January inputs ready before opening the regional matrix."""
from stratbox.domains.russia.rosstat.common.population.editions import BULLETIN, OPERATIONAL
from stratbox.sdk.analytical.regional.inputs import _in_calendar
from stratbox.sdk.space.acquisition.population import publish
from stratbox.sdk.space.acquisition.sources import original
from stratbox.shared.errors.failures import ExecutionFailure


def ensure_records(space, cutoff, warnings, checkpoint, *, bulletin_years=()):
    for choice in space.select_population(roles=("regions",)):
        if not _in_calendar(BULLETIN, choice.issue, cutoff):
            continue
        checkpoint()
        if choice.target == OPERATIONAL and choice.issue in bulletin_years:
            warnings.append(f"Population {choice.issue}: preferred bulletin present but not qualified.")
            continue
        if choice.regions_ref is not None:
            state = space.store.probe(choice.regions_ref)
            if state == "ready":
                continue
            if state == "restorable":
                space.store.restore(choice.regions_ref)
                continue
            if state == "conflict":
                raise ValueError("A published population record changed.")
        elif choice.restriction != "records_required":
            warnings.append(f"Population {choice.issue}: {choice.restriction}.")
            continue
        try:
            route = space.routes.resolve(choice.target)
            item = original(space, choice.target, choice.original, route.asset_id)
            with space.box() as box:
                publish(space, box, route, item, {"original_refs": (choice.original,)}, roles=("regions",))
        except (ExecutionFailure, FileNotFoundError, ValueError) as error:
            checkpoint()
            reason = getattr(error, "code", type(error).__name__)
            warnings.append(f"Population {choice.issue} {choice.target}: records unavailable ({reason}).")

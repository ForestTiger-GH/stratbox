"""Discover standard callables and prepare independent source jobs in one service."""
from argparse import ArgumentParser
import json
from pathlib import Path
from time import monotonic

from stratbox.actions.preparation import InvocationRequest
from stratbox.sdk import StrategyBox, format_result
from stratbox.sdk.machine import progress_view
from stratbox.sdk.notebook import display_progress
from stratbox.shared.data.materials.carriers import Material


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, help='Local FNS SME JSON publication')
    parser.add_argument('--issue', required=True, help='Publication date in YYYY-MM-DD format')
    progress = parser.add_mutually_exclusive_group()
    progress.add_argument('--progress', action='store_true', help='Show live command progress and physical stages')
    progress.add_argument('--progress-json', action='store_true', help='Print the final machine-readable progress view')
    parser.add_argument('--detail', choices=('compact', 'standard', 'detailed'), default='standard')
    args = parser.parse_args()
    source = 'fns.sme'
    material = Material(args.file.read_bytes(), 'application/json', source)
    request = InvocationRequest(
        'scenario.series.refresh', {'material': material, 'issue': args.issue}, target=source,
    )

    with StrategyBox() as box:
        if not args.progress_json:
            print([entry['id'] for entry in box.discover(kind='scenario').entries])
        plan = box.prepare('cascade.sources.refresh', inputs={'members': (request,)})
        handle = box.submit(plan)
        wait_budget = 60.0
        if args.progress:
            deadline = monotonic() + wait_budget
            display_progress(handle, timeout=max(0.0, deadline - monotonic()), detail=args.detail)
            wait_budget = max(0.0, deadline - monotonic())

        with handle.result(timeout=wait_budget) as result:
            if args.progress_json:
                print(json.dumps(progress_view(handle), sort_keys=True))
                return result.outcome != 'succeeded'
            if not args.progress:
                print(handle.snapshot())
            print(format_result(result))
            if result.diagnostics:
                occurrence = result.diagnostics[0]
                print(box.describe_diagnostic(result, occurrence.diagnostic_id))
            if result.outcome == 'succeeded':
                print([len(value.rows) for value in result.output('results')])
            return result.outcome != 'succeeded'


if __name__ == '__main__':
    raise SystemExit(main())

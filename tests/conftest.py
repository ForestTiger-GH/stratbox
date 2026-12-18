from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))



def pytest_terminal_summary(terminalreporter):
    """Report graph measurements also when tests run in independent workers."""
    rows = []
    for report in terminalreporter.stats.get('passed', ()):
        if report.when != 'call':
            continue
        data = dict(report.user_properties)
        if 'dependency_counts' in data:
            terminalreporter.write_line(f"Architecture inspection {data['dependency_counts']}")
            for group in data['import_cycles']:
                terminalreporter.write_line(f"Import cycle members {group}")
        if 'analysis_median_seconds' in data:
            rows.append(data)
    for data in sorted(rows, key=lambda row: row['members']):
        terminalreporter.write_line(f"Dependency analysis {data}")

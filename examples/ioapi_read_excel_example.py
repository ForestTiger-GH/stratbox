"""Read a supplied Excel workbook through the current spreadsheet dispatcher.

Usage: python examples/ioapi_read_excel_example.py --path data/input.xlsx --sheet 0
The explicit local file store owns the input file's parent directory.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from stratbox.core.formats.spreadsheets import dispatch
from stratbox.core.storage.filestore import LocalFileStore


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--path', type=Path, required=True, help='Local Excel workbook.')
    parser.add_argument('--sheet', default='0', help='Sheet name or zero-based integer index.')
    args = parser.parse_args()
    path = args.path.resolve()
    try:
        sheet = int(args.sheet)
    except ValueError:
        sheet = args.sheet
    store = LocalFileStore(str(path.parent))
    frame = dispatch.read_df(path.name, store=store, sheet_name=sheet)
    print(f'Read {len(frame)} rows and {len(frame.columns)} columns from {path.name}.')
    print(frame.head(5).to_string(index=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

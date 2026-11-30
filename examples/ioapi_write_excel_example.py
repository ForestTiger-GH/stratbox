"""Write a small Excel workbook through the current spreadsheet dispatcher.

Usage: python examples/ioapi_write_excel_example.py --out data/output.xlsx
The explicit local file store owns the destination file's parent directory.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from stratbox.core.formats.spreadsheets import dispatch
from stratbox.core.storage.filestore import LocalFileStore


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='Local XLSX destination.')
    args = parser.parse_args()
    path = args.out.resolve()
    store = LocalFileStore(str(path.parent))
    frame = pd.DataFrame({'A': [1, 2, 3], 'B': ['one', 'two', 'three']})
    dispatch.write_df(path.name, frame, store=store)
    print(f'Wrote {len(frame)} rows and {len(frame.columns)} columns to {path.name}.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

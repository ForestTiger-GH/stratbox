"""Read a supplied workbook through the optional dataframe backend.

Run: python examples/pandas_read_excel_example.py --path data/input.xlsx --sheet 0
This comparison example performs a technical read without source qualification.
"""

from __future__ import annotations

import argparse

import pandas as pd


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", required=True, help="Path to .xlsx file (local).")
    parser.add_argument("--sheet", default='0', help="Sheet name or index (default: 0).")
    args = parser.parse_args()

    try:
        sheet = int(args.sheet)
    except ValueError:
        sheet = args.sheet
    df = pd.read_excel(args.path, sheet_name=sheet)
    print(f"INFO: read ok rows={len(df)} cols={len(df.columns)}")
    print("INFO: head:")
    print(df.head(5).to_string(index=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

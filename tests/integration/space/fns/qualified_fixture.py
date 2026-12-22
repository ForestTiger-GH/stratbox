"""Close the Q1 control on every supplied geography, including the national subtotal."""
import json

from .fixtures import sme_json


def complete_sme():
    rows = json.loads(sme_json())
    regional = rows[-1]
    # The simple parser fixture deliberately leaves the higher-level counters open.
    for index, row in enumerate(rows[:-1]):
        for key, value in regional.items():
            if key.startswith(('cnt_total', 'cnt_ul_', 'cnt_ip_')):
                row[key] = value if index < 2 else 0
    return json.dumps(rows, ensure_ascii=False).encode()

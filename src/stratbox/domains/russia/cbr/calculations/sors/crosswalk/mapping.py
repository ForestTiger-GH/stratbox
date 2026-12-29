from __future__ import annotations

from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError
from stratbox.shared.errors.context import reference_context

import importlib.resources as resources
from contextlib import contextmanager
from contextvars import ContextVar
from io import BytesIO
import json
from hashlib import sha256
import re

import pandas as pd
from stratbox.shared.evidence import SourcePayload, UsedInputReceipt

_RESOURCE_PACKAGE = 'stratbox.domains.russia.cbr.calculations.sors.crosswalk'
_RESOURCE_DIR = '_resources'
_capture = ContextVar("sors_mapping_inputs", default=None)


@contextmanager
def capture_mapping_inputs(record):
    token = _capture.set((record, {}))
    try:
        yield
    finally:
        _capture.reset(token)


def _resource_bytes(name: str, media_type: str) -> bytes:
    capture = _capture.get()
    if capture is not None and name in capture[1]:
        return capture[1][name]
    data = resources.files(_RESOURCE_PACKAGE).joinpath(_RESOURCE_DIR, name).read_bytes()
    if capture is not None:
        record, cached = capture
        record(UsedInputReceipt.for_payload(SourcePayload(data, media_type, name), "sors_crosswalk_resource"))
        cached[name] = data
    return data


def _read_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(BytesIO(_resource_bytes(name, "text/csv")), dtype=str).fillna('')


def mapping_content_fingerprint() -> str:
    digest = sha256()
    for name, media_type in (
        ("crosswalk_manifest.json", "application/json"),
        ("legacy_atoms.csv", "text/csv"),
        ("legacy_node_membership.csv", "text/csv"),
        ("atom_class_edges.csv", "text/csv"),
    ):
        data = _resource_bytes(name, media_type)
        digest.update(name.encode())
        digest.update(len(data).to_bytes(8, "big"))
        digest.update(data)
    return digest.hexdigest()


def read_crosswalk_manifest() -> dict[str, object]:
    result = json.loads(_resource_bytes("crosswalk_manifest.json", "application/json"))
    result["mapping_fingerprint"] = mapping_content_fingerprint()
    return result


def validate_mapping_fingerprint(mapping_fingerprint: str | None = None) -> dict[str, object]:
    manifest = read_crosswalk_manifest()
    actual = manifest["mapping_fingerprint"]
    if mapping_fingerprint is not None and mapping_fingerprint != actual:
        raise StratboxValueError('sors.crosswalk_mapping_identity_mismatch', context=reference_context(expected_ref=mapping_fingerprint, observed_ref=actual))
    return manifest


def read_legacy_atoms() -> pd.DataFrame:
    out = _read_csv('legacy_atoms.csv')
    if out['atom_code'].duplicated().any():
        raise StratboxValueError('sors.crosswalk_atoms_duplicate', context={'duplicate_count': int(out['atom_code'].duplicated(keep=False).sum())})
    return out


def read_legacy_membership() -> pd.DataFrame:
    out = _read_csv('legacy_node_membership.csv')
    if out.duplicated(['node_code', 'atom_code']).any():
        raise StratboxValueError('sors.crosswalk_memberships_duplicate', context={'duplicate_count': int(out.duplicated(['node_code', 'atom_code'], keep=False).sum())})
    atoms = set(read_legacy_atoms()['atom_code'].astype(str))
    unknown = sorted(set(out['atom_code'].astype(str)) - atoms)
    if unknown:
        raise StratboxValueError('sors.crosswalk_atom_unknown', context={'relation': 'membership', 'unknown_count': len(unknown)})
    return out


def _expand_codes(spec: str, valid: set[str]) -> tuple[str, ...]:
    result: list[str] = []
    for token in str(spec).split():
        match = re.fullmatch(r'(\d{2})-(\d{2})', token)
        if match:
            lo, hi = map(int, match.groups())
            if lo > hi:
                raise StratboxValueError('sors.crosswalk_class_range_invalid', context={'lower': lo, 'upper': hi})
            result.extend(
                f'{value:02d}'
                for value in range(lo, hi + 1)
                if f'{value:02d}' in valid
            )
        elif token in valid:
            result.append(token)
        else:
            raise StratboxValueError('sors.crosswalk_class_unknown', context=reference_context(class_ref=token))
    expanded = tuple(dict.fromkeys(result))
    if not expanded:
        raise StratboxValueError('sors.crosswalk_class_selection_empty', context=reference_context(selection_ref=spec))
    return expanded


def read_crosswalk_scenarios(mapping_fingerprint: str) -> tuple[str, ...]:
    manifest = validate_mapping_fingerprint(mapping_fingerprint)
    scenarios = tuple(str(value) for value in manifest.get('scenario_ids', ()))
    if not scenarios:
        raise StratboxValueError('sors.crosswalk_scenarios_empty', context={})
    return scenarios


def read_atom_class_edges(
    okved2_classes: pd.DataFrame,
    mapping_fingerprint: str,
    scenario_id: str,
) -> pd.DataFrame:
    manifest = validate_mapping_fingerprint(mapping_fingerprint)
    mapping_fingerprint = manifest['mapping_fingerprint']
    known_scenarios = set(str(value) for value in manifest.get('scenario_ids', ()))
    if scenario_id not in known_scenarios:
        raise StratboxValueError('sors.crosswalk_unknown_scenario', context={'expected_count': len(known_scenarios), **reference_context(scenario_ref=scenario_id)})

    source = _read_csv('atom_class_edges.csv')
    source = source[source['scenario_id'].astype(str).eq(scenario_id)].copy()
    if source.empty:
        raise StratboxValueError('sors.crosswalk_edges_empty', context=reference_context(scenario_ref=scenario_id))

    atoms = read_legacy_atoms()
    atom_types = atoms.set_index('atom_code')['atom_type'].astype(str).to_dict()
    unknown_atoms = sorted(set(source['atom_code'].astype(str)) - set(atom_types))
    if unknown_atoms:
        raise StratboxValueError('sors.crosswalk_atom_unknown', context={'relation': 'scenario', 'unknown_count': len(unknown_atoms), **reference_context(scenario_ref=scenario_id)})
    duplicate_atoms = source['atom_code'].astype(str).duplicated()
    if duplicate_atoms.any():
        values = sorted(source.loc[duplicate_atoms, 'atom_code'].astype(str).unique())
        raise StratboxValueError('sors.crosswalk_atom_specification_duplicate', context={'duplicate_count': len(values), **reference_context(scenario_ref=scenario_id)})

    valid_classes = set(okved2_classes['class_code'].astype(str))
    records: list[dict[str, object]] = []
    for row in source.itertuples(index=False):
        atom_code = str(row.atom_code)
        classes = _expand_codes(str(row.okved2_classes), valid_classes)
        for class_code in classes:
            records.append(
                {
                    'mapping_fingerprint': mapping_fingerprint,
                    'scenario_id': scenario_id,
                    'atom_code': atom_code,
                    'atom_type': atom_types[atom_code],
                    'class_code': class_code,
                    'edge_kind': str(row.edge_kind),
                    'evidence_type': str(row.evidence_type),
                    'comment': str(row.comment),
                }
            )
    out = pd.DataFrame(records)
    if out.duplicated(['atom_code', 'class_code']).any():
        raise StratboxValueError('sors.crosswalk_edges_duplicate', context={'duplicate_count': int(out.duplicated(['atom_code', 'class_code'], keep=False).sum()), **reference_context(scenario_ref=scenario_id)})

    represented_atoms = set(out['atom_code'].astype(str))
    missing_atoms = sorted(set(atom_types) - represented_atoms)
    if missing_atoms:
        raise StratboxValueError('sors.crosswalk_atoms_missing', context={'missing_count': len(missing_atoms), **reference_context(scenario_ref=scenario_id)})
    represented_classes = set(out['class_code'].astype(str))
    missing_classes = sorted(valid_classes - represented_classes)
    if missing_classes:
        raise StratboxValueError('sors.crosswalk_classes_missing', context={'missing_count': len(missing_classes), **reference_context(scenario_ref=scenario_id)})

    technical = out[out['atom_type'].eq('technical_use_category')]
    economic = out[~out['atom_type'].eq('technical_use_category')]
    for atom_code, group in economic.groupby('atom_code', sort=False):
        if len(group) == len(valid_classes):
            raise StratboxValueError('sors.crosswalk_unrestricted_economic_atom', context=reference_context(scenario_ref=scenario_id, atom_ref=atom_code))
    if technical.empty:
        raise StratboxValueError('sors.crosswalk_technical_mass_missing', context=reference_context(scenario_ref=scenario_id))

    atom_order = {
        code: position
        for position, code in enumerate(atoms['atom_code'].astype(str), start=1)
    }
    class_order = okved2_classes.set_index('class_code')['class_order'].astype(int).to_dict()
    out['atom_order'] = out['atom_code'].map(atom_order)
    out['class_order'] = out['class_code'].map(class_order)
    return out.sort_values(['atom_order', 'class_order'], kind='stable').reset_index(
        drop=True
    )


def build_crosswalk_relations_grid(edges: pd.DataFrame) -> pd.DataFrame:
    records: list[dict[str, object]] = []
    mapping_fingerprint = str(edges['mapping_fingerprint'].iloc[0])
    scenario_id = str(edges['scenario_id'].iloc[0])
    for atom_code, group in edges.groupby('atom_code', sort=False):
        records.append(
            {
                'mapping_fingerprint': mapping_fingerprint,
                'scenario_id': scenario_id,
                'relation_id': f'crosswalk:{scenario_id}:atom:{atom_code}',
                'relation_kind': 'LEGACY_ATOM_FLOW_CONSERVATION',
                'legacy_atom_code': str(atom_code),
                'okved2_class_codes': tuple(group['class_code'].astype(str)),
                'evidence_type': '|'.join(
                    sorted(set(group['evidence_type'].astype(str)))
                ),
                'comment': str(group['comment'].iloc[0]),
            }
        )
    for class_code, group in edges.groupby('class_code', sort=False):
        records.append(
            {
                'mapping_fingerprint': mapping_fingerprint,
                'scenario_id': scenario_id,
                'relation_id': f'crosswalk:{scenario_id}:class:{class_code}',
                'relation_kind': 'OKVED2_CLASS_FLOW_CONSERVATION',
                'legacy_atom_code': None,
                'okved2_class_codes': (str(class_code),),
                'incoming_legacy_atoms': tuple(group['atom_code'].astype(str)),
                'evidence_type': '|'.join(
                    sorted(set(group['evidence_type'].astype(str)))
                ),
                'comment': 'OKVED2 class equals the sum of incoming allowed atom flows.',
            }
        )
    return pd.DataFrame(records)

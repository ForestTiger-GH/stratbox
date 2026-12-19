"""Compile explicit source-to-common decisions. Unknowns stay in source observations."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
import json
import re

from .registry import digest, encode


def _text(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError("universe.missing_identity")
    return value


def _date(value):
    result = date.fromisoformat(_text(value))
    if result.isoformat() != value:
        raise ValueError("universe.period_invalid")
    return result


def _period(row):
    kind = row.get("period_kind")
    if kind in {"as_of", "capture"}:
        point = _date(row.get("period"))
        return point, point
    if kind == "interval":
        start, end = _date(row.get("period_start")), _date(row.get("period_end"))
        if start <= end:
            return start, end
    raise ValueError("universe.period_invalid")


def _number(value):
    """Preserve decimal digits. Never pass an observed number through a float."""
    if not isinstance(value, (str, Decimal, int)) or isinstance(value, bool):
        raise ValueError("universe.invalid_number")
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:[.][0-9]*)?|[.][0-9]+)(?:[eE][+-]?[0-9]+)?", str(value)):
        raise ValueError("universe.invalid_number")
    try:
        number = Decimal(value)
    except InvalidOperation as error:
        raise ValueError("universe.invalid_number") from error
    if not number.is_finite() or abs(number.adjusted()) > 256 or len(number.as_tuple().digits) > 256:
        raise ValueError("universe.invalid_number")
    token = format(number, "f")
    if "." in token:
        token = token.rstrip("0").rstrip(".")
    return token if number else "0"


def _dimensions(value):
    if isinstance(value, str):
        value = json.loads(value or "[]", object_pairs_hook=list)
    if value is not None and not isinstance(value, (list, tuple, dict)):
        raise ValueError("universe.dimensions_invalid")
    pairs = list(value.items()) if isinstance(value, dict) else list(value or ())
    if any(not isinstance(item, (list, tuple)) or len(item) != 2 for item in pairs):
        raise ValueError("universe.dimensions_invalid")
    items = {_text(name): token for name, token in pairs}
    if len(items) != len(pairs):
        raise ValueError("universe.dimensions_invalid")
    return encode(items).decode()


class Review:
    """Map only approved units, measures and subjects effective throughout a period."""

    def __init__(self, model, mappings, dictionaries):
        entities = {}
        # Packaged editions pin the underlying resources. Only a separate
        # reviewed entity dictionary can authorize or narrow a crosswalk.
        dictionaries = [item for item in dictionaries if "reference_pack" not in item]
        for dictionary in dictionaries:
            for entity, label in dictionary["entities"].items():
                if entities.setdefault(_text(entity), _text(label)) != label:
                    raise ValueError("universe.dictionary_conflict")
        self.entities = defaultdict(list)
        for mapping in mappings:
            for item in mapping["entities"]:
                namespace, subject = _text(item["namespace"]), _text(item["subject"])
                entity = _text(item["entity"])
                if dictionaries and entity not in entities:
                    raise ValueError("universe.unknown_entity")
                start = _date(item.get("from", "0001-01-01"))
                end = _date(item.get("to", "9999-12-31"))
                previous = self.entities[(namespace, subject)]
                if start > end or any(start <= hi and end >= lo for lo, hi, _ in previous):
                    raise ValueError("universe.mapping_overlap")
                previous.append((start, end, entity))
        self.measures = {}
        self.qualifiers = {}
        definitions = {}
        for item in model["measures"] if model is not None else ():
            target, metric = _text(item["target"]), _text(item["metric"])
            measure = _text(item["measure"])
            unit, quantity = _text(item["unit"]), _text(item["measure_kind"])
            scale = _number(item["scale"])
            signature = (unit, quantity, scale)
            if (Decimal(scale) <= 0 or (target, metric) in self.measures
                    or definitions.setdefault(measure, signature) != signature):
                raise ValueError("universe.measure_conflict")
            qualifiers = {name: _text(item[name]) for name in (
                "methodology_identity", "definition_identity", "frequency", "basis",
                "release_status", "reference_identity") if name in item}
            self.qualifiers[target, metric] = (qualifiers, _text(item["comparison_identity"])
                                               if "comparison_identity" in item else "")
            self.measures[target, metric] = (measure, *signature)

    def project(self, target, row):
        """Return a fact candidate, or one explicit restriction for the source row."""
        measure = self.measures.get((target, row.get("metric")))
        if measure is None:
            return None, "measure_unmapped"
        code, unit, quantity, scale = measure
        if row.get("unit") != unit or row.get("measure_kind") != quantity:
            return None, "measure_mismatch"
        supplied_scale = row.get("scale")
        if supplied_scale in (None, ""):
            if scale != "1":
                return None, "scale_unknown"
        elif _number(supplied_scale) != scale:
            return None, "scale_mismatch"
        start, end = _period(row)
        mappings = self.entities.get((row.get("subject_namespace"), row.get("subject")), ())
        entity = next((name for lo, hi, name in mappings if lo <= start and end <= hi), None)
        if entity is None:
            return None, "entity_unmapped"
        status = row.get("value_status")
        if status != "reported":
            return None, "value_not_reported"
        value = _number(row.get("value"))
        required, comparison = self.qualifiers[target, row["metric"]]
        if any(row.get(name) != expected for name, expected in required.items()):
            return None, "measurement_definition_mismatch"
        dimensions = json.loads(_dimensions(row.get("dimensions")))
        if "_qualification" in dimensions:
            raise ValueError("universe.reserved_dimension")
        # A reviewed equivalence can deliberately reconcile different publisher methods.
        # Otherwise retain observed distinctions, including different bases at equal dates.
        meanings = {k: row[k] for k in ("methodology_identity", "definition_identity", "frequency",
                     "basis", "release_status", "reference_identity") if row.get(k)}
        if comparison:
            meanings = {"comparison_identity": comparison}
        if meanings:
            dimensions["_qualification"] = meanings
        fields = (entity, code, unit, quantity, scale, row["period_kind"], str(start), str(end),
                  _text(row.get("perimeter")), encode(dimensions).decode())
        return (digest(fields), *fields, value), ""

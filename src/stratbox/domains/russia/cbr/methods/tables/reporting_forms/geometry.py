"""Methods tables reporting_forms geometry."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from types import MappingProxyType
from stratbox.domains.russia.cbr.methods.tables.reporting_forms.layouts.accounts import CHANNELS


FIELDS = MappingProxyType({
    "101": (("REGN",), ("NUM_SC",), CHANNELS, ("PLAN", "A_P"), "balance"),
    "102": (("REGN",), ("CODE",), (("VALUE", ("SIM_ITOGO", "SIM_ITOG", "SIM_R")),), (), "pnl"),
    "123": (("REGN",), ("C1",), (("VALUE", ("C3",)),), (), "capital"),
    "134": (("REGN",), ("C1",), (("C3", ("C3",)),), (), "published_fields"),
    "135": (("REGN",), ("C1_3",), (("actual", ("C2_3",)),), (), "section3"),
    "802": (("REGN_GKO",), ("STR",), (("total", ("VSEGO",)),
        ("consolidation_plus", ("KORR_P",)), ("consolidation_minus", ("KORR_M",)),
        ("intragroup_adjustment", ("KORR_GR",))), (), "main"),
    "803": (("REGN_GKO",), ("RAZDEL", "STR"), (("KORR_P", ("KORR_P",)),
        ("KORR_M", ("KORR_M",)), ("VSEGO", ("VSEGO",))), (), "published_fields"),
    "805": (("REGN_GKO", "REGN"), ("NAME_NORM", "C1_3"), (("actual", ("FAKT_ZN", "C2_3")),), (), "normatives"),
})


def _field(names, alternatives):
    return next((name for name in alternatives if name in names), None)


def _shape(physical, settings):
    names = {item.name: item for item in physical.fields}
    subjects, codes, channels, extras, dataset = FIELDS[settings.code]
    subject = _field(names, subjects)
    code_fields = tuple(codes) if settings.code == "803" else ((_field(names, codes),) if _field(names, codes) else ())
    selected = tuple((channel, _field(names, alternatives)) for channel, alternatives in channels)
    if subject is None or not code_fields or not selected or selected[0][1] is None:
        return None
    if settings.code in {"134", "803"}:
        if any(name not in names or (names[name].field_type, names[name].length) != (kind, width)
               for name, kind, width in settings.required_fields):
            raise StratboxValueError("cbr.form_published_geometry_mismatch")
        if any(value is None for _, value in selected):
            raise StratboxValueError("cbr.form_published_field_missing")
    return subject, code_fields, tuple((key, value) for key, value in selected if value is not None), extras, dataset

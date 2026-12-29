"""fns / methods / tables / legal rows."""
from stratbox.shared.errors import StratboxValueError
from datetime import date
from dataclasses import dataclass
from stratbox.domains.russia.fns.common.mappings import (
    PARTITIONS, PREFIXES, SOURCE_PATTERN, REVIEWED_THROUGH, epoch,
)
from stratbox.domains.russia.fns.common.dates import parse_day
import json
import hashlib
import re
from stratbox.domains.russia.fns.common import legal_numbers as modern


class HistoryError(StratboxValueError):
    pass


def _header_row(sheet):
    """Require both printed alphabetic column labels and source indicator 1."""
    matches = [
        row
        for row in range(min(22, sheet.nrows))
        if str(sheet.cell_value(row, 0)).strip().upper() in ("А", "A")
        and str(sheet.cell_value(row, 1)).strip().upper() in ("Б", "B")
        and modern.code(sheet.cell_value(row, 2), 2) == "01"
    ]
    if len(matches) != 1:
        raise HistoryError('fns.source.indicator_number_row_unresolved')
    return matches[0]


def indicator_plan(sheet):
    """Select constructs from the publisher's column captions and numbers.

    Older editions move or omit bankruptcy states. The raw source indicator
    number becomes the native role prefix.
    """
    header_row = _header_row(sheet)
    captions = {}
    for col in range(2, sheet.ncols):
        text = " ".join(
            str(sheet.cell_value(row, col)).replace("\n", " ").lower()
            for row in range(4, header_row)
        )
        captions[col] = re.sub(r"\s+", " ", text).strip()
    if (not re.search(r"юридическ\w*\s+лиц|юр\.\s*лиц|\bюл\b", captions[2])
            or is_registration_record_label(captions[2])
            or re.search(r"\b(?:тыс|млн|процент|руб)", captions[2])):
        raise HistoryError('fns.source.indicator_number_row_unresolved')
    proceedings = [
        col
        for col, text in captions.items()
        if re.search(r"процедур\w*.*банкротств", text)
    ]
    ceased = [col for col, text in captions.items() if "в порядке банкротства" in text]
    if len(ceased) != 1 or len(proceedings) > 1:
        raise HistoryError('fns.source.bankruptcy_caption_ambiguous')
    loc = {"total": 2, "ceased_bankruptcy": ceased[0]}
    if proceedings:
        loc["in_bankruptcy_procedure"] = proceedings[0]
    result = {}
    for meaning, col in loc.items():
        number = modern.code(sheet.cell_value(header_row, col), 2)
        if number is not None and sum(modern.code(sheet.cell_value(header_row, c), 2) == number
                                      for c in range(2, sheet.ncols)) != 1:
            raise HistoryError('fns.source.source_indicator_column_ambiguous')
        if number is None:
            raise HistoryError('fns.source.source_indicator_code_missing')
        result[meaning] = (col, "c" + number, str(int(number)))
    if len({value[0] for value in result.values()}) != len(result):
        raise HistoryError('fns.source.source_selected_columns_overlap')
    return header_row, result


def _geography(sheet, row):
    """Return the original geographic key without guessing a district code."""
    name = sheet.cell_value(row, 1)
    if not isinstance(name, str) or not name.strip():
        return None
    name_lower = name.strip().casefold()
    number = modern.code(sheet.cell_value(row, 0), 2)
    if name_lower == "российская федерация" or "федеральный округ" in name_lower:
        if number is not None:
            raise HistoryError('fns.source.aggregate_has_unexpected_numeric_code')
        return ("", name)
    if number is not None and modern.REGION_RE.fullmatch(number):
        return (number, name)
    return None


def _kind_control(book, geography, kinds, mappings_by_kind, expected):
    """Cross-check each *reported* observation against its transposed sheet."""
    code, name = geography
    candidates = [code] if code else [name, name.strip()]
    sheet_name = next((n for n in candidates if n in book.sheet_names()), None)
    if sheet_name is None and not code:
        return 0, []
    if sheet_name is None:
        return 0, [{'territory_code': code, 'territory_name': name,
                    'issue': 'REGION_CONTROL_NOT_PUBLISHED'}]
    sheet = book.sheet_by_name(sheet_name)
    found = {}
    for row in range(sheet.nrows):
        if sheet.ncols < 3:
            continue
        kind = modern.code(sheet.cell_value(row, 1), 4)
        if kind not in kinds:
            continue
        if kind in found:
            raise HistoryError('fns.source.duplicate_control_kind', context={"subject": str(geography)})
        found[kind] = {}
        for meaning, (col, _, _) in mappings_by_kind[kind].items():
            if col >= sheet.ncols:
                raise HistoryError('fns.source.control_measure_column_missing')
            literal = sheet.cell_value(row, col)
            found[kind][meaning] = (None if literal in ('', None, '-', '...', '…', 'x', 'х') else
                modern.integer(literal, 'fns.source.control_value_not_integer'))
    # The transposed region view can itself omit publisher categories.
    # Such omissions are recorded as source inconsistencies. They do not
    # erase values present on the selected legal-kind worksheets.
    disagreements = []
    for missing_kind in sorted(set(kinds) - set(found)):
        disagreements.append(
            {
                "territory_code": code,
                "territory_name": name,
                "kind": missing_kind,
                "issue": "REGION_CONTROL_KIND_NOT_PUBLISHED",
                "kind_sheet_values": expected[missing_kind],
            }
        )
    checked = 0
    for kind in sorted(set(kinds) & set(found)):
        for meaning in mappings_by_kind[kind]:
            if found[kind][meaning] is None or expected[kind][meaning] is None:
                disagreements.append({'territory_code': code, 'territory_name': name,
                    'kind': kind, 'meaning': meaning, 'issue': 'REGION_CONTROL_UNAVAILABLE'})
                continue
            checked += 1
            if found[kind][meaning] != expected[kind][meaning]:
                disagreements.append(
                    {
                        "territory_code": code,
                        "territory_name": name,
                        "kind": kind,
                        "meaning": meaning,
                        "issue": "REGION_CONTROL_VALUE_DIFFERS",
                        "kind_sheet_value": expected[kind][meaning],
                        "region_sheet_value": found[kind][meaning],
                    }
                )
    return checked, disagreements


def is_registration_record_label(label):
    """Exclude a count of registration *records*, not a legal-entity kind.

    This is based exclusively on the current release's national-summary label.
    It does not exclude legal entities merely described as specially registered.
    """
    if not isinstance(label, str):
        return False
    words = " ".join(label.casefold().split())
    return bool(
        re.search(r"запис\w*\s+(?:о\s+)?(?:государственн\w*\s+)?регистрац\w*", words)
        or re.search(r"регистрационн\w*\s+запис\w*", words)
    )


@dataclass(frozen=True, slots=True)
class NativeCount:
    region: str
    label: str
    field: str
    value: int
    row: int
    column: int
    coordinate: str
    token: str | None
    caption: str


def _header_evidence(sheet, header_row, reference_date):
    labels = tuple(str(sheet.cell_value(row, col)).strip()
                   for row in range(header_row) for col in range(min(32, sheet.ncols))
                   if sheet.cell_value(row, col) != "")
    heading = " ".join(labels).casefold()
    if re.search(r"раздел\s*(?:2|ii)\b", heading):
        raise HistoryError('fns.source.source_section_one_not_published')
    dates = set(re.findall(r"(?:по состоянию на|на дату|на)\s*(\d{2}\.\d{2}\.20\d{2})", heading))
    if any(parse_day(token) != reference_date for token in dates):
        raise HistoryError('fns.1yur.reporting_date_invalid')
    return labels, tuple(sorted(dates))


def project_book(book, reference_date, *, checkpoint=None, fields=()):
    """Project reviewed historical fields from source cells without opening a file."""
    layout = epoch(reference_date)
    partition = PARTITIONS[layout]
    sheet_names = set(book.sheet_names())
    inventory = set(getattr(book, 'inventory', sheet_names))
    requested = set(fields)
    if any(not SOURCE_PATTERN.fullmatch(field) for field in requested):
        raise HistoryError('statistics.invalid_selection')
    prefixes = {field.split('_')[0] for field in fields}
    if prefixes - PREFIXES[layout].keys():
        raise HistoryError('fns.source.unreviewed_source_indicator', context={"subject": next(
            field for field in fields if field.split('_')[0] not in PREFIXES[layout])})
    candidate_codes = sorted(
        name
        for name in inventory
        if re.fullmatch(r"1[0-2][0-9]{2}", name) and name != "1300"
    )
    if not candidate_codes and "Российская Федерация" in sheet_names:
        national_title = str(
            book.sheet_by_name("Российская Федерация").cell_value(0, 0)
        ).casefold()
        if "раздел 2" in national_title:
            raise HistoryError('fns.source.source_section_one_not_published')
    if not (
        12 <= len(candidate_codes) <= 90 and "Российская Федерация" in sheet_names
    ):
        raise HistoryError('fns.source.legal_kind_sheets_unexpected')
    nation = book.sheet_by_name("Российская Федерация")
    if 'раздел 2' in str(nation.cell_value(0, 0)).casefold():
        raise HistoryError('fns.source.source_section_one_not_published')
    kind_labels_all = {}
    for row in range(nation.nrows):
        number = (
            modern.code(nation.cell_value(row, 1), 4) if nation.ncols >= 2 else None
        )
        if number in candidate_codes:
            label = nation.cell_value(row, 0)
            if not isinstance(label, str) or not label.strip():
                raise HistoryError('fns.source.source_kind_description_missing', context={"subject": number})
            if number in kind_labels_all and kind_labels_all[number] != label:
                raise HistoryError('fns.source.source_kind_description_conflict', context={"subject": number})
            kind_labels_all[number] = label
    if set(kind_labels_all) != set(candidate_codes):
        raise HistoryError('fns.source.source_national_kind_summary_incomplete')
    excluded_non_entity_sheets = {
        code: label
        for code, label in kind_labels_all.items()
        if is_registration_record_label(label)
    }
    kinds = [
        code for code in candidate_codes if code not in excluded_non_entity_sheets
    ]
    if not 12 <= len(kinds) <= 90:
        raise HistoryError('fns.source.legal_entity_kind_count_unexpected')
    if requested:
        selected_kinds = {field.split('_')[1] for field in fields}
        needed = selected_kinds | {partition[0]}
        if selected_kinds.intersection(partition) and set(partition) <= set(kinds):
            needed.update(partition)
        kinds = [kind for kind in kinds if kind in needed]
    if not kinds or set(kinds) - sheet_names:
        raise HistoryError('fns.source.kind_coverage_incomplete')
    kind_labels = {code: kind_labels_all[code] for code in kinds}
    master_order = None
    order_disagreements = []
    excluded_incomplete_kind_sheets = {}
    records = {}
    common_mapping = None
    mappings_by_kind = {}
    coordinates, headers, anchors, captured_dates = {}, {}, {}, set()
    printed = {}
    controls, gaps = [], []
    for kind in kinds:
        if checkpoint is not None:
            checkpoint()
        sheet = book.sheet_by_name(kind)
        header_row = _header_row(sheet)
        if sheet.ncols == 3:
            # Publisher prints only indicator 1 for this legal-kind sheet.
            if modern.code(sheet.cell_value(header_row, 2), 2) != "01":
                raise HistoryError('fns.source.total_only_sheet_number_unexpected', context={"subject": kind})
            mapping = {"total": (2, "c01", "1")}
        else:
            header_row, mapping = indicator_plan(sheet)
            if common_mapping is None:
                common_mapping = dict(mapping)
            for meaning, (col, prefix, number) in mapping.items():
                if (meaning not in common_mapping or common_mapping[meaning][1] != prefix
                        or sheet.ncols <= col
                        or modern.code(sheet.cell_value(header_row, col), 2) != number.zfill(2)):
                    raise HistoryError('fns.source.indicator_code_differs_between_kinds',
                        context={'kind': kind, 'meaning': meaning})
        printed[kind] = tuple(value[1] for value in mapping.values())
        labels, dates = _header_evidence(sheet, header_row, reference_date)
        headers[kind] = labels
        captured_dates.update(dates)
        if requested:
            relevant = {field.split('_')[0] for field in fields if field.endswith('_' + kind)}
            if kind in partition:
                relevant.update(field.split('_')[0] for field in fields
                                if field.split('_')[1] in partition)
            mapping = {key: value for key, value in mapping.items() if value[1] in relevant}
        for meaning, (col, prefix, _) in mapping.items():
            anchors[prefix + '_' + kind] = {
                'header_row': header_row + 1, 'column': col + 1,
                'caption': ' '.join(str(sheet.cell_value(row, col)).strip() for row in range(header_row)
                                    if sheet.cell_value(row, col) != '')}
        mappings_by_kind[kind] = mapping
        order = []
        locations = {}
        for row in range(header_row + 1, sheet.nrows):
            geo = _geography(sheet, row)
            if geo is None:
                continue
            counts = {}
            for meaning, (col, prefix, _) in mapping.items():
                literal = sheet.cell_value(row, col)
                if literal in ('', None, '-', '...', '…', 'x', 'х'):
                    cell = sheet.cell(row, col)
                    gaps.append({'field': prefix + '_' + kind,
                        'subject': geo[0] + ':' + geo[1] if geo[0] else geo[1],
                        'status': 'missing' if literal in ('', None) else 'withheld',
                        'raw_token': cell.raw_token if cell else None,
                        'coordinate': cell.coordinate if cell else f'R{row + 1}C{col + 1}'})
                    counts[meaning] = None
                else:
                    counts[meaning] = modern.integer(literal, 'fns.source.source_count_not_integer')
            if geo in locations:
                raise HistoryError('fns.source.duplicate_geography_row')
            locations[geo] = row
            order.append(geo)
            records.setdefault(geo, {})[kind] = counts
        coordinates[kind] = locations
        if master_order is None:
            master_order = order
        elif order != master_order:
            if set(order) != set(master_order):
                excluded_incomplete_kind_sheets[kind] = {
                    "reason": "SOURCE_KIND_WORKSHEET_GEOGRAPHIC_COVERAGE_DIFFERS",
                    "missing_geographies": [
                        list(geo) for geo in master_order if geo not in order
                    ],
                    "extra_geographies": [
                        list(geo) for geo in order if geo not in master_order
                    ],
                }
            else:
                first = next(
                    (
                        i
                        for i, (left, right) in enumerate(zip(master_order, order))
                        if left != right
                    ),
                    None,
                )
                order_disagreements.append(
                    {
                        "kind_code": kind,
                        "first_different_source_row_index": first,
                        "canonical_source_kind_code": kinds[0],
                        "issue": "SAME_PUBLISHED_TERRITORIES_DIFFERENT_ORDER",
                    }
                )
    if partition[0] not in kinds or common_mapping is None:
        raise HistoryError('fns.source.source_bankruptcy_columns_not_published')
    expected_prefixes = set(PREFIXES[layout])
    for kind, observed in printed.items():
        if set(observed) != expected_prefixes and (kind == partition[0] or observed != ('c01',)):
            raise HistoryError('fns.source.source_metric_code_inconsistent')
        if len(observed) > 1:
            roles = {'total': 'not_ceased', 'in_bankruptcy_procedure': 'bankruptcy_proceedings',
                     'ceased_bankruptcy': 'ceased_bankruptcy_liquidation'}
            if any(PREFIXES[layout].get(prefix) != roles[meaning]
                   for meaning, (_, prefix, _) in mappings_by_kind[kind].items()):
                raise HistoryError('fns.source.source_metric_code_inconsistent')
    if excluded_incomplete_kind_sheets:
        retained = [k for k in kinds if k not in excluded_incomplete_kind_sheets]
        reviewed_2019_sparse_release = (
            reference_date == date(2019, 6, 1)
            and retained == ["1000"]
            and (len(excluded_incomplete_kind_sheets) == 32
                 or requested and len(candidate_codes) == 33)
            and all(
                [
                    list(geo)
                    for geo in master_order
                    if geo == ("53", "Новгородская область")
                ]
                == detail["missing_geographies"]
                and not detail["extra_geographies"]
                for detail in excluded_incomplete_kind_sheets.values()
            )
        )
        if (
            (len(excluded_incomplete_kind_sheets) > 8
             or any(detail['missing_geographies'] == [['53', 'Новгородская область']]
                    for detail in excluded_incomplete_kind_sheets.values()))
            and not reviewed_2019_sparse_release
        ):
            raise HistoryError('fns.source.too_many_incomplete_source_kind_sheets', context={"subject": str(len(excluded_incomplete_kind_sheets))})
        kinds = retained
        kind_labels = {k: kind_labels[k] for k in kinds}
        for geo in list(records):
            if geo not in master_order:
                del records[geo]
                continue
            for ignored in excluded_incomplete_kind_sheets:
                records[geo].pop(ignored, None)
    if not (
        12 <= len(kinds) <= 90 or requested and kinds
        or (reference_date == date(2019, 6, 1) and kinds == ["1000"])
    ):
        raise HistoryError('fns.source.too_few_geographically_complete_kinds')
    if common_mapping is None:
        raise HistoryError('fns.source.source_bankruptcy_columns_not_published')
    if (
        not master_order
        or master_order[0][0] != ""
        or master_order[0][1].strip().casefold() != "российская федерация"
    ):
        raise HistoryError('fns.source.source_russia_row_not_first')
    districts = [
        x
        for x in master_order
        if not x[0] and "федеральный округ" in x[1].casefold()
    ]
    subjects = [x for x in master_order if x[0]]
    if (
        not 6 <= len(districts) <= 9
        or not 60 <= len(subjects) <= 110
        or len(master_order) != 1 + len(districts) + len(subjects)
    ):
        raise HistoryError('fns.source.source_geography_perimeter_unexpected')
    repeated = {
        code: [name for k, name in subjects if k == code]
        for code, _ in subjects
        if sum(1 for k, _ in subjects if k == code) > 1
    }
    if any(set(records[geo]) != set(kinds) for geo in master_order):
        raise HistoryError('fns.source.kind_coverage_incomplete')
    source_differences = []
    for kind in kinds:
        for meaning in mappings_by_kind[kind]:
            if any(records[geo][kind][meaning] is None for geo in (master_order[0], *subjects)):
                controls.append({'code': 'country', 'field': mappings_by_kind[kind][meaning][1] + '_' + kind,
                    'subject': master_order[0][1], 'actual': None, 'expected': None,
                    'status': 'unverified', 'operands': ()})
                continue
            total = int(records[master_order[0]][kind][meaning])
            territorial = sum(int(records[geo][kind][meaning]) for geo in subjects)
            prefix = mappings_by_kind[kind][meaning][1]
            controls.append({'code': 'country', 'field': prefix + '_' + kind,
                'subject': master_order[0][1], 'actual': total, 'expected': territorial,
                'status': 'verified' if total == territorial else 'conflict', 'operands': ()})
            if total != territorial:
                source_differences.append(
                    {
                        "kind_code": kind,
                        "meaning": meaning,
                        "reported_russia": total,
                        "sum_territorial_rows": territorial,
                        "difference": total - territorial,
                    }
                )
    crosschecked = 0
    orientation_differences = []
    for geo in master_order:
        if geo[0] in repeated:
            # A single code does not identify which of the source's
            # overlapping territories a transposed sheet represents.
            # Both rows remain in the evidence; do not double-match them.
            continue
        cells, disagreements = _kind_control(
            book, geo, kinds, mappings_by_kind, records[geo]
        )
        crosschecked += cells
        orientation_differences.extend(disagreements)
        if len(orientation_differences) > 5000:
            raise HistoryError('fns.source.source_orientation_conflict_too_broad')
    disputed = set()
    for difference in orientation_differences:
        if difference['issue'] != 'REGION_CONTROL_VALUE_DIFFERS':
            continue
        kind, meaning = difference['kind'], difference['meaning']
        field = mappings_by_kind[kind][meaning][1] + '_' + kind
        code, name = difference['territory_code'], difference['territory_name']
        subject = code + ':' + name if code else name
        disputed.add((subject, field))
        controls.append({'code': 'orientation', 'status': 'conflict', 'field': field,
            'subject': subject, 'actual': int(difference['kind_sheet_value']),
            'expected': int(difference['region_sheet_value']), 'operands': ()})
    if set(partition) <= set(kinds):
        for meaning in mappings_by_kind[partition[0]]:
            if not all(meaning in mappings_by_kind[kind] for kind in partition):
                continue
            prefix = mappings_by_kind[partition[0]][meaning][1]
            for geo in master_order:
                if any(records[geo][kind][meaning] is None for kind in partition):
                    continue
                terms = tuple((prefix + '_' + kind, int(records[geo][kind][meaning]), 'published')
                              for kind in partition)
                actual, commercial, nonprofit = (term[1] for term in terms)
                subject = geo[0] + ':' + geo[1] if geo[0] else geo[1]
                controls.append({'code': 'partition', 'field': terms[0][0], 'subject': subject,
                    'actual': actual, 'expected': commercial + nonprofit, 'operands': terms[1:],
                    'status': 'verified' if actual == commercial + nonprofit else 'conflict'})
    result_columns = []
    coverage = {}
    metric_order = ("total", "in_bankruptcy_procedure", "ceased_bankruptcy")
    for meaning in metric_order:
        matching = [kind for kind in kinds if meaning in mappings_by_kind[kind]]
        if not matching:
            continue
        prefixes = {mappings_by_kind[kind][meaning][1] for kind in matching}
        if len(prefixes) != 1:
            raise HistoryError('fns.source.source_metric_code_inconsistent')
        prefix = next(iter(prefixes))
        result_columns.extend(prefix + "_" + kind for kind in matching)
        coverage[meaning] = matching
    def counts():
        for geo in master_order:
            if checkpoint is not None:
                checkpoint()
            for meaning in metric_order:
                for kind in coverage.get(meaning, ()):
                    if records[geo][kind][meaning] is None:
                        continue
                    column, prefix, _ = mappings_by_kind[kind][meaning]
                    row = coordinates[kind][geo]
                    cell = book.sheet_by_name(kind).cell(row, column)
                    if cell is None:
                        raise HistoryError('fns.source.source_selected_cell_missing')
                    field = prefix + '_' + kind
                    yield NativeCount(*geo, field, int(records[geo][kind][meaning]), row + 1,
                                      column + 1, cell.coordinate, cell.raw_token,
                                      anchors[field]['caption'])

    source_map = {
        meaning: {
            "source_column_index_0based": column,
            "source_indicator": number,
            "native_prefix": prefix,
        }
        for meaning, (column, prefix, number) in (
            common_mapping or {"total": (2, "c01", "1")}
        ).items()
    }
    return counts(), {
        'layout': layout, 'layout_reviewed': reference_date <= REVIEWED_THROUGH,
        'selected_fields': tuple(fields or result_columns),
        'source_fields': tuple(field for field in result_columns if not requested or field in requested),
        'control_fields': tuple(field for field in result_columns if requested and field not in requested),
        'headers': headers, 'field_anchors': anchors, 'date_anchors': tuple(sorted(captured_dates)),
        'gaps': tuple(gaps), 'controls': tuple(controls), 'disputed': tuple(sorted(disputed)),
        "rows": len(master_order),
        "regions": len(subjects),
        "federal_districts": len(districts),
        "legal_kinds": len(kinds),
        "source_indicator_map": source_map,
        "source_kind_metric_coverage": coverage,
        "crosschecked_values": crosschecked,
        "kind_codes": kinds,
        "national_territorial_differences": source_differences,
        "overlapping_territory_codes": repeated,
        "geographic_order": "canonical_first_legal_kind_sheet",
        "source_sheet_order_disagreements": order_disagreements,
        "orientation_disagreements_count": len(orientation_differences),
        "orientation_disagreements_sha256": (
            hashlib.sha256(
                json.dumps(
                    orientation_differences,
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode("utf-8")
            ).hexdigest()
            if orientation_differences
            else None
        ),
        "orientation_disagreements": orientation_differences[:50],
        "kind_labels": kind_labels,
        "excluded_source_non_entity_sheets": excluded_non_entity_sheets,
        "excluded_incomplete_kind_sheets": excluded_incomplete_kind_sheets,
    }

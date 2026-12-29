"""Named-goal transport for independently retained, native CBR survey tables."""
from dataclasses import replace
from datetime import date

from stratbox.actions.model import MethodRef
from stratbox.actions.model.domains import CommandSpec
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.reuse import WorkDependency
from stratbox.domains.russia.cbr.methods.records.surveys import PROFILE, native_tables, project_table, verify
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.harmonisation.specs import ExtractionSpec
from stratbox.shared.errors import ErrorRef
from .survey_roles import ROLES, settings, vintage


def declare(record):
    if record.id not in ROLES:
        return record
    commands = dict(record.commands)
    spec = commands['command.table.interpret']
    commands['command.workbook.decode'] = CommandSpec(MethodRef(
        'stratbox.domains.russia.cbr.methods.tables.statistics.extraction:decode',
        work_dependencies=(WorkDependency('workbook_parser', 'revision', PROFILE.schema),)),
        spec.settings, spec.applicability, parameters=parameter_contracts(('fields', 'statistical_selection')),
        direct_errors=(ErrorRef('statistics.invalid_selection'),))
    commands['command.records.validate'] = CommandSpec(
        MethodRef('stratbox.domains.russia.cbr.methods.records.surveys:validate'), spec.settings, spec.applicability)
    roles = ROLES[record.id]
    extractions = tuple(ExtractionSpec(roles[v.variant_id], {'value': v.quantity_kind or 'published'},
        sheets=(roles[v.variant_id],), layout_guards=(v.sheet_pattern, v.period_basis))
        for v in spec.settings.variants if v.role == 'statistics')
    return replace(record, statistical_service=__name__, commands=commands, extractions=extractions,
                   record_profile_ids=profiles(record.id))


def catalog():
    """Only native roles are advertised until independent comparisons are recorded."""
    return tuple(dict(series=series, tables=tuple(roles.values()), profile=PROFILE.id,
                      support=tuple(v.variant_id for v in settings()[series].variants if v.role == 'metadata'),
                      permitted_uses=PROFILE.eligible_uses, pending='independent_cell_review')
                 for series, roles in ROLES.items())


def codes(series):
    # A workbook role is not a statistical indicator.
    return {}


def synonym(key):
    return None


def candidate(series, aligned_date):
    return None


def default_issue(series):
    return 'rolling'


def check_issue(series, issue):
    if issue != 'rolling':
        raise ValueError('cbr.survey.rolling_only')


def profiles(series):
    return (PROFILE.id,)


def supplied_filename(series, issue):
    return None


def filename(target, issue, table, selection, edition):
    key = table.replace('.', '-')
    suffix = '' if selection == 'full' else '-part-' + fingerprint(selection)[:12]
    return f"{target.rsplit('.', 1)[1]}-{key}{suffix}-{edition[:12]}.csv"


def plan_table(goal):
    if (goal.result != 'records' or goal.regions or (goal.profile and goal.profile != PROFILE.id)
            or goal.select and (len(goal.select) != 1 or goal.table)):
        raise ValueError('cbr.survey.native_only')
    key = goal.table or (goal.select[0] if goal.select else '')
    roles = ROLES[goal.target].values()
    if not (vintage(key) if 'vintage' in roles else key in roles):
        raise ValueError('cbr.survey.worksheet_required')
    for day in goal.periods:
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError('cbr.survey.period')
    return dict(table=key, fields=(key,), controls=(), checks=('sheet', 'period', 'unit'),
                profile=PROFILE.id, regions=(), periods=goal.periods, edition=goal.edition or '')


def extraction_options(series, mask, issue):
    issue['sheet_roles'] = mask
    return {'fields': mask}

"""Source-specific planning and projection behind the common named-goal interface."""
from dataclasses import replace
from datetime import timedelta

from stratbox.actions.model import MethodRef
from stratbox.actions.model.domains import CommandSpec
from stratbox.actions.model.reuse import WorkDependency
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.domains.russia.cbr.methods.records.workbooks import PROFILE, native_tables, project, verify
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.datasets.statistical import StatisticalTable
from .indicators import FIELDS, candidates, extraction
from .workbooks import BOOKS


DERIVED = 'cbr.industry.derived'


def calculated_tables(series):
    """Report exactly the named derived requests supplied by this workbook family."""
    book = BOOKS[series]
    ratios = tuple(key.replace('overdue.', 'overdue_share.') for key in book.roles
                   if key.startswith('overdue.'))
    industry = tuple(member + '.' + key for member in ('apk', 'lpk') for key in book.roles
                     if book.layout == 'X')
    return ratios + industry


def alignment_scope(series):
    book = BOOKS[series]
    if book.code == 'F09':
        return 'conditional', 'budget_level_and_account_scope'
    if book.code == 'C20':
        return 'conditional', 'benchmark_structure'
    if book.code == 'C16':
        return 'conditional', 'issuance_heading_and_interval'
    if book.code == 'F06':
        return 'conditional', 'from_2019_07_01'
    if book.layout == 'F':
        return 'conditional', 'district_heading_date_and_activity_band'
    if book.layout == 'M' or book.code == 'F08':
        return 'conditional', 'reviewed_components_only'
    return 'declared', ''


def profiles(series):
    book = BOOKS[series]
    ids = [PROFILE.id]
    if book.layout == 'X':
        ids.append(DERIVED)
    if 'overdue.rub' in book.roles:
        ids.append('cbr.overdue_share')
    return tuple(ids)


def declare(record):
    book = BOOKS.get(record.id)
    if not book:
        return record
    commands = dict(record.commands)
    spec = commands['command.observations.align']
    if book.layout in ('A', 'R', 'M'):
        commands['command.workbook.decode'] = CommandSpec(MethodRef(
            'stratbox.domains.russia.cbr.methods.tables.statistics.extraction:decode',
            work_dependencies=(WorkDependency('workbook_parser', 'revision', 'workbook.physical.v3.' + book.code),)),
            commands['command.table.interpret'].settings, spec.applicability,
            parameters=parameter_contracts(('fields', 'statistical_selection')),
            direct_errors=(ErrorRef('statistics.invalid_selection'),))
    # The standard action owns its selectors. Changing the authored alignment
    # here would invalidate the rule reference attached by author_source.
    commands['command.observations.standardise'] = CommandSpec(
        MethodRef('stratbox.domains.russia.cbr.methods.alignment.sheets:standardise'),
        spec.settings, spec.applicability, parameters=parameter_contracts(('properties', 'languages', 'use')))
    commands['command.records.validate'] = CommandSpec(
        MethodRef('stratbox.domains.russia.cbr.methods.records.workbooks:validate'), spec.settings, spec.applicability)
    return replace(record, statistical_service=__name__, commands=commands, extractions=extraction(book),
                   record_profile_ids=profiles(record.id))


def codes(series):
    return {(table if len(candidates(BOOKS[series], table)) == 1 else table + '.' + str(index)): member
            for (source, table, index), (member, _) in FIELDS.items() if source == series}


def synonym(key):
    return None


def candidate(series, aligned_date):
    book = BOOKS[series]
    if book.rolling:
        return None
    return aligned_date + timedelta(days=1)


def plan_fields(series, issue, members, profile=None):
    known = codes(series)
    fields = tuple(dict.fromkeys(known[m].dimension_values['table'] for m in members if m in known))
    return dict(fields=fields, controls=(), checks=('sheet',), parser_controls=(),
                gaps=tuple(m for m in members if m not in known), profiles=profiles(series))


def default_issue(series):
    return 'rolling' if BOOKS[series].rolling else None


def check_issue(series, issue):
    if (issue == 'rolling') != BOOKS[series].rolling:
        raise ValueError('cbr.sheet.issue_model_mismatch')


def plan_table(goal):
    book = BOOKS[goal.target]
    if goal.select and (len(goal.select) != 1 or goal.table):
        raise ValueError('cbr.sheet.one_table_per_goal')
    table = goal.table or (goal.select[0] if goal.select else None)
    if not table and len(book.roles) == 1:
        table, = book.roles
    if not table:
        raise ValueError('cbr.sheet.table_required')
    parent = table
    profile = PROFILE.id
    if table not in book.roles and table not in calculated_tables(goal.target):
        raise ValueError('cbr.sheet.unknown_table')
    if table.startswith(('apk.', 'lpk.')) and book.layout == 'X':
        parent = table.split('.', 1)[1]
        profile = DERIVED
        if goal.result != 'records' or goal.periods or goal.regions:
            raise ValueError('cbr.sheet.derived_scope_required')
    if table.startswith('overdue_share.'):
        parent = table.replace('overdue_share.', 'overdue.')
        profile = 'cbr.overdue_share'
        if goal.result != 'records' or goal.periods or goal.regions:
            raise ValueError('cbr.sheet.derived_scope_required')
    if parent not in book.roles or goal.profile and goal.profile != profile:
        raise ValueError('cbr.sheet.unknown_table')
    controls = (parent.replace('overdue.', 'debt.'),) if parent.startswith(('overdue.', 'district.overdue.')) else ()
    return dict(table=table, profile=profile, fields=(parent,), controls=controls, checks=('sheet',), periods=goal.periods,
                regions=goal.regions or (), edition=goal.edition or '')


def project_table(source, demand):
    if isinstance(source, StatisticalTable):
        source = (source,)
    elif not isinstance(source, tuple):
        source = native_tables(source)
    matches = tuple(t for t in source if t.table in (demand.table, demand.fields[0])
                    and t.issue == demand.issue and t.series == demand.series
                    and (not demand.edition or t.edition == demand.edition))
    if len(matches) != 1:
        raise ValueError('cbr.sheet.missing_or_ambiguous')
    table, = matches
    verify(table)
    if table.kind == 'derived':
        if table.table != demand.table or table.semantics.get('use', 'regional') != 'regional':
            raise ValueError('cbr.sheet.derived_scope_required')
        return table
    if table.kind != 'native':
        raise ValueError('cbr.sheet.native_required')
    if demand.profile == 'cbr.overdue_share':
        from stratbox.domains.russia.cbr.calculations.arrears import share
        return share(table)
    if demand.profile == DERIVED:
        from stratbox.domains.russia.cbr.calculations.industry.records import derive
        return derive(table, demand.table.split('.')[0], use='regional')
    if table.coverage.scope == 'full':
        return project(table, demand.periods, demand.regions)
    if not (demand.periods or demand.regions) or table.coverage.scope != fingerprint((demand.periods, demand.regions)):
        raise ValueError('cbr.sheet.full_parent_required')
    return table


def filename(target, issue, table, selection, edition):
    book = BOOKS[target]
    part = '' if selection == 'full' else '-part-' + fingerprint(selection)[:12]
    return f"{book.stem}-{issue}-{table.replace('.', '-')}{part}-{edition[:12]}.csv"


def supplied_filename(series, issue):
    book = BOOKS[series]
    if book.rolling:
        return None
    prefix = {'C07': '01_05_A_Debt_corp', 'C08': '01_04_A_New_loans_corp',
              'C17': '01_03_C_Loans_corp_by_fd_activity', 'C18': '01_12_A_Loans_sme_by_fd_activity'}
    return prefix[book.code] + '_' + issue.replace('-', '') + '.xlsx'


def extraction_options(series, mask, issue):
    book = BOOKS[series]
    if book.layout == 'X':
        return {}  # workbook controls span all nine debt and issuance roles
    issue['sheet_roles'] = mask
    return {} if book.layout == 'F' else {'fields': mask}

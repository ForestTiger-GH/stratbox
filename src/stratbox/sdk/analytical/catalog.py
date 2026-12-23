"""One finite set of task contracts. Adapters are loaded only for execution."""
from dataclasses import dataclass
from datetime import date
from importlib import import_module
from pathlib import Path
from types import MappingProxyType

from stratbox.actions.products.regional_mart.contracts import DEFAULT_PROFILE, PERIOD_PROFILES, PROFILE_ID
from stratbox.sdk.analytical.formats import requested_formats

EXTRA_MODULES = MappingProxyType({
    'http': ('requests', 'urllib3'), 'dataframe': ('numpy', 'pandas'),
    'excel': ('openpyxl', 'xlsxwriter'), 'excel-legacy': ('xlrd', 'olefile'),
    'excel-binary': ('pyxlsb',),
    'dbf': ('dbfread',), 'rar': ('rarfile',), 'notebooks': ('packaging',),
})

_MODES = ('update', 'offline', 'refresh', 'rebuild')
_STAGED = frozenset({'source', 'index', 'input_dir', 'original_inputs', 'data_root', 'source_inputs',
                     'originals_dir', 'space_form_files', 'space_form_conflicts', 'registered_reports',
                     'rejected_reports', 'inventory_problem', 'profile_id'})
_TRANSFER = frozenset({'zip_output', 'zip_compression', 'archive_filename', 'output_format',
                       'include_originals_in_zip', 'include_report_in_zip'})
_PRESENTATION = frozenset({'output_filename', 'output_basename', 'series_dir_name', 'include_year_dir'})
_EXECUTION = frozenset({'allow_partial', 'window', 'save_originals', 'save_models', 'save_records', 'records_only',
                        'probe_missing_selected_forms',
                        'max_history_rows', 'max_parallel', 'max_publications', 'max_dbf_members',
                        'max_archive_bytes', 'show_catalog', 'format_preference'})


@dataclass(frozen=True, slots=True)
class Parameter:
    name: str
    kind: str
    default: object = None
    required: bool = False
    choices: tuple[str, ...] = ()

    @property
    def scope(self):
        if self.name in _TRANSFER:
            return 'transfer'
        if self.name in _PRESENTATION:
            return 'presentation'
        if self.name in _EXECUTION:
            return 'execution'
        return 'content'

    def descriptor(self):
        result = dict(type=self.kind, default=list(self.default) if isinstance(self.default, tuple) else self.default,
                      scope=self.scope)
        if self.required:
            result['required'] = True
        if self.choices:
            result['choices'] = list(self.choices)
        return result


@dataclass(frozen=True, slots=True)
class ModuleRequirement:
    group: str
    module: str
    purpose: str
    conditional: bool = False


_PURPOSES = MappingProxyType({
    'notebooks': 'metadata', 'http': 'publisher access', 'dataframe': 'table processing',
    'rar': 'RAR extraction', 'excel-legacy': 'legacy workbook input',
})


@dataclass(frozen=True, slots=True)
class TaskSpec:
    id: str
    module: str
    recipe: str
    output: str
    product: str | None
    coverage: str
    targets: tuple[str, ...]
    extras: tuple[str, ...]
    parameters: tuple[Parameter, ...]
    managed_only: tuple[Parameter, ...] = ()
    forced: tuple[tuple[str, object], ...] = ()
    modes: tuple[str, ...] = _MODES
    reusable: bool = False

    @property
    def optional_dependencies(self):
        return tuple(module for extra in self.extras for module in EXTRA_MODULES[extra])

    def installation_extras(self, *, mode='update', network='cbr', formats=None, profile=None,
                            options=None, reopen=False):
        """Project the selectable source and output capabilities onto package extras."""
        if mode not in self.modes or network not in {'registered', 'offline', 'cbr'}:
            raise ValueError('Unknown mode or network policy.')
        if type(reopen) is not bool:
            raise TypeError('reopen must be a boolean.')
        if reopen:
            return ()
        options = {} if options is None else options
        local = mode in {'offline', 'rebuild'} or network == 'offline'
        if self.recipe == 'regional':
            selected = options.get('profile')
            if profile is not None and selected is not None and profile != selected:
                raise ValueError('Conflicting regional profiles.')
            profile = selected if profile is None else profile
            self.managed_parameters(profile)
            if profile == PROFILE_ID:
                return ('excel',)
            local = local or options.get('prepare') == 'local' or options.get('snapshot_id') is not None
        if self.id == 'escrow_history' and options.get('records_only'):
            local = True
        if self.recipe == 'forms':
            local = local or options.get('originals_dir') is not None
            if formats is None:
                formats = options.get('format_preference')
            if formats is not None:
                formats = _form_formats(formats)
        return tuple(extra for extra in self.extras
                     if not (extra == 'http' and local)
                     and not (extra == 'rar' and formats is not None and 'rar' not in formats))

    def runtime_requirements(self, **selection):
        """Project the actual managed readers and writers, preserving installation extras."""
        groups = self.installation_extras(**selection)
        modules = [ModuleRequirement('notebooks', 'packaging', _PURPOSES['notebooks'])]
        for group in groups:
            if group == 'excel':
                modules.append(ModuleRequirement(group, 'openpyxl', 'XLSX processing'))
                if self.recipe == 'regional':
                    modules.append(ModuleRequirement(group, 'xlsxwriter', 'regional workbook output'))
                continue
            if group == 'dbf' and self.recipe == 'forms':
                # These routes consume DBFReader or restored physical evidence.
                continue
            if group == 'excel-legacy' and self.recipe == 'history':
                # The two declared histories accept OOXML and, for escrow, HTML.
                continue
            for name in EXTRA_MODULES[group]:
                modules.append(ModuleRequirement(group, name, _PURPOSES[group],
                                                 conditional=group in {'rar', 'excel-legacy'}))
        return tuple(modules)

    def managed_parameters(self, profile=None):
        if self.recipe == 'regional':
            if profile == PROFILE_ID:
                return (Parameter('profile', 'string', PROFILE_ID, choices=(PROFILE_ID,)),
                        *(p for p in self.parameters if p.name not in _STAGED))
            if profile is not None and profile not in PERIOD_PROFILES:
                raise ValueError('Unknown regional profile.')
            return self.managed_only
        forced = dict(self.forced)
        return tuple(p for p in self.parameters if p.name not in _STAGED and p.name not in forced) + self.managed_only

    @property
    def managed(self):
        return self.managed_parameters()

    @property
    def defaults(self):
        return {p.name: p.default for p in self.managed}

    @property
    def content_fields(self):
        return tuple(p.name for p in self.managed if p.scope == 'content')

    def descriptor(self):
        return dict(id=self.id, kind='analytical_task', modes=list(self.modes), recipe=self.recipe,
                    output=self.output, product=self.product, coverage=self.coverage,
                    optional_dependencies=list(self.optional_dependencies),
                    installation_extras=list(self.extras),
                    local_extras=list(self.installation_extras(mode='offline')),
                    parameters={p.name: p.descriptor() for p in self.parameters},
                    managed=dict(entry='DataSpace.run', modes=list(self.modes), forced=dict(self.forced),
                                 parameters={p.name: p.descriptor() for p in self.managed}))


def _specs():
    return (
        TaskSpec('cbr_originals', 'stratbox.sdk.analytical.originals',
                 'originals', 'originals', None, 'source_assets',
                 (), ('http',), (
            Parameter('source_ids', 'string_list', None),
            Parameter('allow_partial', 'boolean', True),
            Parameter('archive_filename', 'string', 'CBR Collected Files.zip'),
            Parameter('window', 'integer', None),
        ),),
        TaskSpec('frank_rg', 'stratbox.sdk.analytical.frank_directory',
                 'delivered', 'originals', None, 'report_inventory',
                 (), (), (
            Parameter('input_dir', 'local_directory', '/content'),
            Parameter('cleanup_mode', 'string', 'archive_only'),
            Parameter('confirmation', 'string', None),
            Parameter('zip_compression', 'string', 'stored'),
            Parameter('include_report_in_zip', 'boolean', True),
            Parameter('show_catalog', 'boolean', True),
            Parameter('max_files', 'integer', 1000),
            Parameter('max_archive_gib', 'number', 16),
            Parameter('expected_families', 'string_list', None),
            Parameter('allow_partial', 'boolean', True),
            Parameter('max_member_bytes', 'integer', None),
            Parameter('max_unpacked_bytes', 'integer', None),
        ),),
        TaskSpec('dbf_csv', 'stratbox.sdk.analytical.forms.exports',
                 'forms', 'technical', None, 'form_issue_members',
                 ('cbr.reporting_forms.publications',), ('http', 'rar'), (
            Parameter('date_from', 'date', '2023-01-01'),
            Parameter('date_to', 'date', '2028-01-01'),
            Parameter('dates_override', 'string_list', None),
            Parameter('form_codes', 'string_list', None),
            Parameter('probe_missing_selected_forms', 'boolean', False),
            Parameter('format_preference', 'string_list', ('rar', 'zip', 'dbf')),
            Parameter('series_dir_name', 'string', 'regulatory-reporting'),
            Parameter('include_year_dir', 'boolean', True),
            Parameter('default_text_encoding', 'string', 'cp866'),
            Parameter('encoding_overrides', 'encoding_map', None),
            Parameter('strict', 'boolean', True),
            Parameter('allow_partial', 'boolean', True),
            Parameter('keep_source_archives', 'boolean', False),
            Parameter('zip_compression', 'string', 'deflated'),
            Parameter('originals_dir', 'local_directory', None),
            Parameter('index', 'local_index', None),
            Parameter('max_parallel', 'integer', None),
            Parameter('max_publications', 'integer', 5000),
            Parameter('max_dbf_members', 'integer', 20000),
            Parameter('save_originals', 'boolean', False),
            Parameter('save_dbf', 'boolean', False),
            Parameter('max_archive_bytes', 'integer', 16 * 1024**3),
        ),),
        TaskSpec('banking_forms', 'stratbox.sdk.analytical.forms.banking',
                 'forms', 'wiki', 'cbr.forms.workbook', 'form_issue_subjects',
                 ('cbr.reporting_forms.f101',), ('http', 'dataframe', 'excel', 'dbf', 'rar'), (
            Parameter('form_codes', 'string_list', ('101', '102', '123', '135', '802', '805')),
            Parameter('date_from', 'date', '2024-01-01'),
            Parameter('date_to', 'date', None),
            Parameter('banks', 'subjects', None),
            Parameter('banking_groups', 'subjects', None),
            Parameter('subjects_by_form', 'subject_map', None),
            Parameter('allow_partial', 'boolean', True),
            Parameter('format_preference', 'string_list', ('rar', 'zip', 'dbf')),
            Parameter('probe_missing_selected_forms', 'boolean', True),
            Parameter('originals_dir', 'local_directory', None),
            Parameter('max_history_rows', 'integer', 3_000_000),
            Parameter('index', 'local_index', None),
            Parameter('zip_output', 'boolean', True),
            Parameter('save_originals', 'boolean', False),
            Parameter('save_models', 'boolean', False),
        ), forced=(('zip_output', False),), reusable=True,),
        TaskSpec('industry_apk', 'stratbox.sdk.analytical.history.industry',
                 'history', 'wiki', 'cbr.industries.workbook', 'source_periods',
                 (), ('http', 'dataframe', 'excel', 'excel-legacy'), (
            Parameter('date_from', 'date', '2019-02-01'),
            Parameter('date_to', 'date', None),
            Parameter('series', 'string_list', ('debt', 'issuance')),
            Parameter('industry_codes', 'string_list', ('apk', 'total')),
            Parameter('include_metadata', 'boolean', False),
            Parameter('geography_policy', 'string', 'latest'),
            Parameter('geography_date', 'date', None),
            Parameter('revision_policy', 'string', 'reject'),
            Parameter('allow_missing_values', 'boolean', True),
            Parameter('zip_output', 'boolean', True),
            Parameter('archive_filename', 'string', 'CBR_Industries_APK_Total.zip'),
            Parameter('max_history_rows', 'integer', 3_000_000),
            Parameter('issues', 'date_map', None),
            Parameter('original_inputs', 'local_originals', None),
            Parameter('accepted_issues', 'accepted_issues', None),
            Parameter('source_inputs', 'local_index', None),
        ), forced=(('zip_output', False),), reusable=True,),
        TaskSpec('escrow_history', 'stratbox.sdk.analytical.history.escrow',
                 'history', 'wiki', 'cbr.escrow.history', 'source_layouts',
                 ('cbr.project_finance.escrow',), ('http', 'dataframe', 'excel', 'excel-legacy'), (
            Parameter('date_from', 'date', None),
            Parameter('date_to', 'date', None),
            Parameter('regions_mode', 'string', 'latest', choices=('latest', 'custom')),
            Parameter('custom_regions', 'string_list', ()),
            Parameter('revision_policy', 'string', 'reject'),
            Parameter('output_format', 'string', 'zip', choices=('xlsx', 'zip')),
            Parameter('include_originals_in_zip', 'boolean', True),
            Parameter('output_basename', 'string', 'Escrow Accounts'),
            Parameter('allow_partial', 'boolean', True),
            Parameter('issues', 'string_list', ()),
            Parameter('original_inputs', 'local_originals', None),
            Parameter('accepted_issues', 'accepted_issues', None),
            Parameter('source_inputs', 'local_index', None),
        ), forced=(('output_format', 'xlsx'),), reusable=True, managed_only=(
            Parameter('save_originals', 'boolean', True),
            Parameter('save_records', 'boolean', True),
            Parameter('records_only', 'boolean', False),
        )),
        TaskSpec('kep2', 'stratbox.sdk.analytical.kep2',
                 'main_workbook', 'wiki', 'rosstat.kep2.monthly', 'indicator_formats',
                 ('rosstat.short_term_indicators',), ('excel',), (
            Parameter('source', 'local_workbook', None, required=True),
            Parameter('issue', 'string', None),
            Parameter('output_filename', 'string', 'rosstat_output.xlsx'),
            Parameter('include_evidence', 'boolean', True),
            Parameter('include_metadata', 'boolean', True),
            Parameter('include_csv', 'boolean', False),
            Parameter('formats', 'string_list', None),
            Parameter('allow_partial', 'boolean', True),
        ), reusable=True,),
        TaskSpec('regional_mart', 'stratbox.sdk.analytical.regional.pilot',
                 'regional', 'wiki', 'regional_mart', 'regional_edition',
                 (), ('http', 'dataframe', 'excel', 'excel-legacy', 'rar'), (
            Parameter('data_root', 'local_catalog', None, required=True),
            Parameter('date_from', 'date', None, required=True),
            Parameter('date_to', 'date', None, required=True),
            Parameter('snapshot_id', 'string', None),
            Parameter('geography', 'string_list', ('iso3166-1-alpha2:RU',)),
            Parameter('allow_partial', 'boolean', False),
        ), managed_only=(
            Parameter('profile', 'string', DEFAULT_PROFILE, choices=PERIOD_PROFILES),
            Parameter('prepare', 'string', 'missing', choices=('missing', 'refresh', 'local')),
            Parameter('date_from', 'date'), Parameter('date_to', 'date'),
            Parameter('snapshot_id', 'string'), Parameter('allow_partial', 'boolean', True),
            Parameter('as_of', 'date'), Parameter('archive_folder', 'local_directory'),
            Parameter('network_targets', 'string_list'),
        ),),
    )


TASKS = MappingProxyType({spec.id: spec for spec in _specs()})


def resolve_task(task):
    return import_module(TASKS[task].module).run


def managed_options(spec, options):
    if spec.recipe == 'delivered' and options.get('cleanup_mode', 'archive_only') != 'archive_only':
        raise ValueError('A managed selection cannot modify source deliveries.')
    options.update(spec.forced)


def _form_formats(formats):
    selected = tuple(formats)
    if not selected or len(set(selected)) != len(selected) or set(selected) - {'rar', 'zip', 'dbf'}:
        raise ValueError('Select ordered RAR, ZIP or DBF format preferences.')
    return selected


def normalize_task(task, options, *, mode=None, snapshot=None):
    """Validate managed intent before discovery, delivery or staging."""
    spec = TASKS[task]
    if mode is not None and mode not in spec.modes:
        raise ValueError('Invalid analytical mode.')
    if spec.recipe == 'regional':
        known = {p.name: p for p in spec.managed_parameters(options.get('profile'))}
        if 'scope' in options and options.get('profile') != PROFILE_ID:
            raise ValueError('The regional calendar determines its publication scope.')
        if any(p.required and options.get(p.name) is None for p in known.values()):
            raise ValueError('Both pilot dates are required.')
    else:
        known = {p.name: p for p in (*spec.parameters, *spec.managed_only)}
    unknown = set(options) - known.keys() - {'scope'}
    if unknown or _STAGED.intersection(options):
        raise ValueError(f'Unsupported managed parameters: {sorted(unknown | _STAGED.intersection(options))}')
    if snapshot is not None and spec.product and spec.product not in snapshot.routes.products:
        raise ValueError(f'Unknown managed product: {spec.product}')
    for name in set(options) & known.keys():
        param, value = known[name], options[name]
        if value is None:
            continue
        if param.kind == 'boolean' and type(value) is not bool:
            if spec.recipe == 'regional':
                raise ValueError(f'{name} must be a boolean.')
            raise TypeError(f'{name} must be a boolean.')
        if param.kind == 'integer' and (type(value) is not int or value < 1):
            raise ValueError(f'{name} must be a positive integer.')
        if param.kind == 'date':
            options[name] = date.fromisoformat(str(value)).isoformat()
        if param.choices and value not in param.choices:
            raise ValueError(f'Invalid {name}.')
    if spec.recipe == 'forms' and 'format_preference' in options:
        options['format_preference'] = _form_formats(options['format_preference'])
    if task == 'dbf_csv':
        from stratbox.sdk.analytical.forms.exports import _asset_id, normalize_encoding
        if 'default_text_encoding' in options or 'encoding_overrides' in options:
            normalize_encoding(options)
        if options.get('form_codes') is not None:
            codes = tuple(dict.fromkeys(_asset_id(value)[-3:] for value in options['form_codes']))
            if not codes:
                raise ValueError('Specify at least one form, or discover all forms.')
            options['form_codes'] = codes
        if options.get('dates_override') is not None:
            dates = tuple(sorted({date.fromisoformat(str(d)).isoformat() for d in options['dates_override']}))
            if not dates or len(dates) * len(options.get('form_codes') or ()) > options.get('max_publications', 5000):
                raise ValueError('Invalid DBF date or form selection size.')
            options['dates_override'] = dates
    if task == 'escrow_history':
        if any(name in options and type(options[name]) is not bool
               for name in ('save_originals', 'save_records', 'records_only')):
            raise TypeError('Escrow storage and input choices must be booleans.')
        if options.get('records_only') and options.get('accepted_issues'):
            raise ValueError('Records-only history requires managed records as its sole entrance.')
    if task == 'industry_apk':
        from stratbox.sdk.analytical.history.industry import validate_selection
        dates = validate_selection(**options)
        if options.get('issues') is not None:
            options['issues'] = dates
    if task == 'banking_forms':
        if 'save_models' in options and type(options['save_models']) is not bool:
            raise ValueError('save_models requires a boolean value.')
        from stratbox.sdk.analytical.forms.selection import FORMS
        codes = tuple(str(code) for code in options.get('form_codes', FORMS))
        if not codes or len(set(codes)) != len(codes) or set(codes) - set(FORMS):
            raise ValueError(f'Choose unique form codes from {FORMS}')
        if 'form_codes' in options:
            options['form_codes'] = codes
        if any(options.get(key) is not None for key in ('banks', 'banking_groups', 'subjects_by_form')):
            from stratbox.sdk.analytical.forms.selection import _choices_for_forms
            _choices_for_forms(codes, options.get('banks'), options.get('banking_groups'), options.get('subjects_by_form'))
    if spec.recipe == 'regional' and options.get('archive_folder') is not None:
        options['archive_folder'] = str(Path(options['archive_folder']).absolute())
    if spec.recipe == 'main_workbook' and options.get('formats') is not None:
        options['formats'] = requested_formats(options['formats'], options.get('include_csv', False))
    managed_options(spec, options)
    return spec

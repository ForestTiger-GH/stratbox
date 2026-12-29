"""Freeze the audited definitions independently of the manifest assemblers."""
from stratbox.actions.cascades._manifest import DEFINITIONS as CASCADES
from stratbox.actions.catalog import catalog_snapshot, load_domains
from stratbox.actions.commands._manifest import DEFINITIONS as COMMANDS
from stratbox.actions.operations._manifest import DEFINITIONS as OPERATIONS
from stratbox.actions.operations.originals.archive.retain_members import RETAIN_MEMBERS
from stratbox.actions.operations.originals.material.retain_local import RETAIN_BYTES, RETAIN_FILE
from stratbox.actions.scenarios._manifest import DEFINITIONS as SCENARIOS
from stratbox.sdk.analytical.catalog import TASKS, resolve_task


EXPECTED_COMMANDS = frozenset("""
command.archive.inspect
command.archive.pack
command.archive.select
command.archive.unpack
command.artifact.commit
command.artifact.materialize
command.artifact.reconcile
command.bounds.optimize
command.bounds.propagate
command.calculate.change
command.calculate.flow
command.calculate.formula
command.calculate.index
command.calculate.ratio
command.comparison.prepare
command.constraints.build
command.coverage.observe
command.csv.decode
command.dataset.ingest
command.dataset.query
command.dbf.decode
command.dbf.export_csv
command.delivery.aggregate
command.delivery.apply
command.delivery.files
command.delivery.prepare
command.delivery.reconcile
command.delivery.zip
command.document.convert
command.document.decode
command.facts.inherit
command.facts.reconcile
command.issue.select
command.json.decode
command.lifecycle.observe_change
command.material.fetch
command.material.identify
command.material.inspect
command.material.list
command.material.maintenance_apply
command.material.maintenance_plan
command.material.read
command.material.receive
command.material.select
command.model.compile
command.model.feasibility
command.model.inputs
command.notification.deliver
command.notification.prepare
command.notification.reconcile
command.observations.align
command.observations.assemble
command.observations.compare
command.observations.merge
command.observations.resolve_revisions
command.observations.select
command.observations.validate
command.processing.assess
command.product.bind
command.product.qualify
command.product.render
command.product.representation_coverage
command.product.seal
command.publication.scan
command.publication.transcribe
command.technical.restore_dbf
command.records.open
command.regional_mart.admit_inputs
command.regional_mart.assemble
command.regional_mart.render
command.regional_mart.verify
command.release.assemble
command.release.materialize_manifest
command.release.prepare
command.release.publish
command.release.reconcile
command.release.replace
command.release.withdraw
command.request.prepare
command.records.extract_group
command.source.assess
command.source.state.read
command.table.extract
command.table.interpret
command.timeseries.adjust
command.timeseries.aggregate
command.timeseries.diagnose
command.timeseries.partition
command.timeseries.prepare
command.timeseries.validate
command.universe.derive
command.universe.integrate
command.universe.slice
command.value.decode
command.value.encode
command.values.certify
command.view.prepare
command.workbook.decode
""".split())

EXPECTED_OPERATIONS = frozenset("""
operation.archive.retain
operation.artifact.materialize
operation.calculate.change
operation.calculate.flow
operation.calculate.formula
operation.calculate.index
operation.calculate.ratio
operation.calculation.apply_table
operation.comparison.prepare
operation.constraints.restore
operation.dataset.ingest
operation.dataset.retain
operation.dbf.export_csv
operation.delivery.deliver
operation.delivery.files
operation.delivery.zip
operation.material.acquire
operation.material.acquire_file
operation.material.acquire_http
operation.material.receive
operation.observations.align
operation.observations.history
operation.observations.merge
operation.observations.validate
operation.processing.apply
operation.product.build
operation.product.member
operation.product.prepare
operation.product.representation_coverage
operation.product.retain
operation.technical.restore_dbf
operation.records.open
operation.regional_mart.admit_inputs
operation.regional_mart.assemble
operation.regional_mart.retain_bundle
operation.release.publish
operation.records.extract_group
operation.series.acquire
operation.series.extract_any
operation.series.extract_archive
operation.series.extract_document
operation.series.extract_structured
operation.series.extract_structured.csv
operation.series.extract_structured.dbf
operation.series.extract_structured.json
operation.series.extract_workbook
operation.source.check
operation.timeseries.adjust
operation.timeseries.aggregate
operation.universe.derive
operation.universe.integrate
operation.universe.slice
""".split())

EXPECTED_SCENARIOS = frozenset("""
scenario.analysis.prepare
scenario.archive.originals
scenario.kep2.render
scenario.product.member
scenario.regional_mart.build
scenario.release.publish
scenario.series.refresh
""".split())

EXPECTED_CASCADES = frozenset("""
cascade.analysis.release
cascade.sources.refresh
""".split())

EXPECTED_SERIES = frozenset("""
cbr.banking_sector_structure.obs_table_20s
cbr.corporate_lending.corp_debt_a
cbr.corporate_lending.corp_debt_c
cbr.corporate_lending.corp_debt_subj
cbr.corporate_lending.corp_new_loans_a
cbr.corporate_lending.corp_new_loans_c
cbr.corporate_lending.corp_new_loans_subj
cbr.corporate_lending.debt_0105a
cbr.corporate_lending.fd_okved2
cbr.corporate_lending.issuance_0104a
cbr.corporate_lending.sme_borrowers_info
cbr.corporate_lending.sme_by_activity
cbr.corporate_lending.sme_debt
cbr.corporate_lending.sme_debt_activity
cbr.corporate_lending.sme_debt_subj_f
cbr.corporate_lending.sme_debt_subj_i
cbr.corporate_lending.sme_fd_okved2
cbr.corporate_lending.sme_ie_debt_activity
cbr.corporate_lending.sme_new_loans_subj_f
cbr.corporate_lending.sme_new_loans_subj_i
cbr.corporate_lending.structure_by_benchmark_interest_rate_type
cbr.exchange_rates.exchange_rate
cbr.external_debt.debt_cur-mat_new
cbr.external_debt.debt_maturity
cbr.external_debt.debt_new
cbr.funding.budget_all
cbr.funding.dep_corp
cbr.funding.dep_entrepreneur
cbr.funding.dep_ind
cbr.funding.dep_ind_no_escrow
cbr.funding.escrow_accounts
cbr.funding.funds_all
cbr.funding.funds_clients
cbr.funding.funds_org
cbr.household_finance.households_bm
cbr.household_finance.households_om
cbr.household_lending.mortgage_debt
cbr.household_lending.mortgage_debt_ind
cbr.household_lending.mortgage_full
cbr.household_lending.mortgage_ihc
cbr.household_lending.mortgage_new_loans
cbr.household_lending.mortgage_quantity
cbr.household_lending.mortgage_scpa_debt
cbr.household_lending.mortgage_scpa_full
cbr.household_lending.mortgage_scpa_new_loans
cbr.household_lending.mortgage_scpa_quantity
cbr.household_lending.new_loans_ind
cbr.monetary_statistics.annex_survey_dc
cbr.monetary_statistics.balance_odc
cbr.monetary_statistics.monetary_agg
cbr.monetary_statistics.survey_cb
cbr.monetary_statistics.survey_dc_new
cbr.monetary_statistics.survey_odc
cbr.project_finance.escrow
cbr.reporting_forms.f101
cbr.reporting_forms.f102
cbr.reporting_forms.f123
cbr.reporting_forms.f134
cbr.reporting_forms.f135
cbr.reporting_forms.f802
cbr.reporting_forms.f803
cbr.reporting_forms.f805
cbr.securities.debt_securities
cbr.service_network.bank_offices
cbr.service_network.territorial_offices
fns.1yur
fns.sme
frg.express.issuance
frg.express.issuance_cards
frg.express.issuance_weekly
frg.express.passives
frg.express.portfolios
frg.rbm.portfolios_q
frg.rbm.volumes_cards_q
frg.rbm.volumes_q
frg.regional.issuance
frg.regional.issuance_cards
frg.regional.issuance_mortgage
frg.regional.portfolios
frg.regional.portfolios_mortgage
frg.special.mortgage_refinancing
minfin.conbud.annual
minfin.conbud.monthly
minfin.conbud.quarterly
minfin.fedbud.annex3.annual
minfin.fedbud.annex3.monthly
minfin.fedbud.annex3.quarterly
minfin.nwf.flows
minfin.nwf.preferred_shares
minfin.nwf.veb_deposits
minfin.nwf.volume
minfin.subbud.annual
minfin.subbud.monthly
minfin.subbud.quarterly
rosstat.population_municipalities
rosstat.population_operational
rosstat.short_term_indicators
rosstat.socioeconomic_regions.industrial_production
""".split())

EXPECTED_FEEDS = frozenset("""
cbr.reporting_forms.publications
domrf.analytics_archive
jpmorgan.global_research
mineconomy.socioeconomic_forecasts
moex.trading_results
frank_rg.delivered_reports
rosstat.population_municipalities.publications
rosstat.population_operational.publications
rosstat.short_term_indicators.publications
rosstat.socioeconomic_regions
rosstat.socioeconomic_russia
""".split())

EXPECTED_CALCULATIONS = frozenset("""
cbr.corporate_lending.debt_apk
cbr.corporate_lending.issuance_apk
cbr.forms.f101.model
cbr.forms.f102.model
cbr.forms.f123.model
cbr.forms.f134.model
cbr.forms.f135.model
cbr.forms.f802.model
cbr.forms.f803.model
cbr.forms.f805.model
cbr.sors
cbr.sors.crosswalk
fns.register_subtotals
fns.stock_change
fns.stock_share
minfin.budget.changes
minfin.budget.period_flows
minfin.budget.ratios
minfin.nwf.changes
minfin.nwf.liquid_assets
rosstat.index_growth
""".split())

EXPECTED_PRODUCTS = frozenset("""
cbr.escrow.history
cbr.forms.workbook
cbr.industries.issue_workbook
cbr.industries.workbook
cbr.offices.table
cbr.sors.workbook
cbr.statistics.table
fns.1yur.regional
fns.sme.regional
minfin.budget.overview
minfin.nwf.overview
rosstat.kep2.monthly
""".split())

P3_ADDITIONS = frozenset({
    'command.inventory.inspect', 'operation.inventory.inspect', 'operation.processing.assess',
    'operation.originals.open', 'operation.originals.retain',
})
P4_ADDITIONS = frozenset({
    'command.records.validate',
    'command.records.encode', 'operation.records.encode', 'command.records.commit',
    'operation.records.retain', 'command.records.reconstruct',
})
P13_ADDITIONS = frozenset({'command.product.verify', 'operation.product.render'})
P10_ADDITIONS = frozenset({'command.observations.standardise', 'operation.observations.standardise'})
P20_ADDITIONS = frozenset({'operation.dbf.convert', 'operation.publication.transcribe',
                           'command.readables.open', 'operation.readables.open', 'operation.readables.retain'})
MARTS = frozenset({
    'scenario.regional_mart.pilot',
    'cascade.marts.build',
    'operation.marts.macro',
    'command.marts.macro',
    'scenario.macro_mart.build',
    'operation.marts.regional',
    'command.marts.regional',
})
PUBLICATIONS = frozenset({
    'command.publication.state.read', 'command.publication.record', 'command.publication.render_readable',
    'operation.publication.watch', 'operation.publication.collect', 'operation.publication.render_readable',
})
ACTIVE_ADDITIONS = PUBLICATIONS | MARTS | P20_ADDITIONS | P10_ADDITIONS | P3_ADDITIONS | P4_ADDITIONS | P13_ADDITIONS


def _ports(ports):
    return {name: (p.type_id, p.alternatives, p.role, p.required, p.collection)
            for name, p in ports.items()}


def test_standard_manifest_census():
    actions = catalog_snapshot().actions
    groups = (
        ('command', COMMANDS, EXPECTED_COMMANDS),
        ('operation', OPERATIONS, EXPECTED_OPERATIONS),
        ('scenario', SCENARIOS, EXPECTED_SCENARIOS),
        ('cascade', CASCADES, EXPECTED_CASCADES),
    )
    assert tuple(len(expected) for _, _, expected in groups) == (98, 52, 7, 2)
    assert len(actions.definitions) == 159 + len(ACTIVE_ADDITIONS)
    for kind, manifest, baseline in groups:
        expected = baseline | {key for key in ACTIVE_ADDITIONS if key.startswith(kind + '.')}
        assert len(manifest) == len(expected)
        assert {item.id for item in manifest} == expected
        assert {item.id for item in actions.list(kind=kind)} == expected
        for item in manifest:
            registered = actions.get(item.id)
            assert item.kind == kind
            assert _ports(registered.inputs) == _ports(item.inputs)
            assert _ports(registered.outputs) == _ports(item.outputs)
            for reference in (item.recipe, getattr(item, 'method', None)):
                if reference is not None:
                    assert callable(reference.resolve()), item.id
            if kind == 'operation':
                assert item.transitions
                for case in item.transitions:
                    for ports, declarations in ((item.inputs, case.needs), (item.outputs, case.produces)):
                        for declaration in declarations:
                            port = ports[declaration.port]
                            assert declaration.kind in {port.type_id, *port.alternatives}, item.id
                    assert all(p.uses for p in case.produces)
                    assert all(n.use for n in case.needs)


def test_reference_route_port_names_and_overlay_roles():
    signatures = {
        'command.request.prepare': ('locator query selection', 'request'),
        'command.material.fetch': ('request retained', 'material evidence request'),
        'command.material.read': ('location', 'material evidence'),
        'command.material.inspect': ('material', 'inspection'),
        'command.material.identify': ('material inspection retained claim request evidence asset', 'material assessment'),
        'command.publication.scan': ('index query prior pages', 'listing coverage'),
        'command.marts.macro': ('records regional_snapshot regional_audit regional_evidence', 'macro'),
        'scenario.macro_mart.build': ('records regional_snapshot regional_audit regional_evidence', 'macro'),
        'cascade.marts.build': ('records', 'macro regional'),
        'command.issue.select': ('listing query', 'selection report'),
        'command.source.assess': ('evidence baseline query acquisition_evidence', 'assessment'),
        'command.archive.inspect': ('material', 'inventory assessment'),
        'command.archive.select': ('inventory', 'selection'),
        'command.archive.unpack': ('material selection', 'members inventory assessment'),
        'command.workbook.decode': ('material', 'physical'),
        'command.json.decode': ('material', 'physical'),
        'command.table.extract': ('physical inventory', 'tables coverage'),
        'command.table.interpret': ('tables issue', 'dataset assessment'),
        'command.observations.validate': ('dataset', 'dataset assessment'),
        'command.observations.align': ('dataset', 'dataset assessment applications unresolved gaps'),
        'command.artifact.commit': ('material destination', 'reference receipt'),
        'operation.material.acquire': ('locator query retained claim', 'material'),
        'operation.material.acquire_http': ('locator query retained claim', 'material'),
        'operation.material.acquire_file': ('locator claim', 'material'),
        'operation.material.receive': ('locator query destination retained claim', 'reference material assessment inspection evidence receipt'),
        'operation.series.extract_workbook': ('material physical tables issue', 'dataset assessment'),
        'operation.series.extract_structured.json': ('material physical tables issue', 'dataset assessment'),
        'operation.series.acquire': ('selection locator query transfers', 'materials outcomes observations'),
        'operation.series.extract_any': ('material physical tables issue', 'dataset assessment'),
        'operation.series.extract_archive': ('material physical tables issue', 'dataset assessment'),
        'operation.series.extract_structured': ('material physical tables issue', 'dataset assessment'),
    }
    standard = catalog_snapshot().actions
    for identifier, (inputs, outputs) in signatures.items():
        declared = standard.get(identifier)
        assert set(declared.inputs) == set(inputs.split()), identifier
        assert set(declared.outputs) == set(outputs.split()), identifier
    for identifier, required in (('command.publication.scan', 'index'), ('command.marts.macro', 'records'),
                                 ('scenario.macro_mart.build', 'records')):
        assert {k for k, v in standard.get(identifier).inputs.items() if v.required} == {required}
    additions = (RETAIN_FILE, RETAIN_BYTES, RETAIN_MEMBERS)
    overlay = standard.with_definitions(*additions)
    assert set(overlay.definitions) - set(standard.definitions) == {
        'operation.analytical.retain_file', 'operation.analytical.receive_file',
        'operation.analytical.retain_archive_members',
    }
    assert RETAIN_MEMBERS.outputs['outcomes'].role == 'diagnostic'
    snapshot = catalog_snapshot(actions=overlay)
    for op in additions:
        assert snapshot.transitions.find(operation=op.id, output_role='originals')


def test_domain_bindings():
    domains = load_domains()
    actions = catalog_snapshot().actions
    assert set(domains.domains) == {'cbr', 'fns', 'frank_rg', 'minfin', 'rosstat',
                                    'domrf', 'jpmorgan', 'mineconomy', 'moex'}
    seen = {'series': set(), 'feed': set(), 'calculation': set(), 'product': set()}
    for owner, domain in domains.domains.items():
        groups = {
            'series': domain.series,
            'feed': domain.common.get('publications', {}),
            'calculation': domain.calculations,
            'product': domain.products,
        }
        for kind, group in groups.items():
            for key, subject in group.items():
                assert key.startswith(('frg.', 'frank_rg.') if owner == 'frank_rg' else owner + '.')
                assert key not in seen[kind]
                seen[kind].add(key)
                assert domains.get(key, kind=kind) == subject
                for command, binding in subject.commands.items():
                    assert actions.get(command).kind == 'command'
                    assert callable(binding.method.resolve()), (key, command)
    assert seen == {'series': EXPECTED_SERIES, 'feed': EXPECTED_FEEDS,
                    'calculation': EXPECTED_CALCULATIONS, 'product': EXPECTED_PRODUCTS}


def test_neutral_competence_requires_both_owners():
    density = 'regional.stationary_offices_per_100k'
    for subset in ((), ('fns',), ('cbr',), ('rosstat',), ('cbr', 'rosstat'), None):
        domains = load_domains(subset)
        enabled = subset is None or {'cbr', 'rosstat'} <= set(subset)
        assert set(domains.neutral_calculations) == ({density} if enabled else set())
        assert set(domains.neutral_products) == (
            {'regional_mart', density + '.table'} if enabled else {'regional_mart'})
        if enabled:
            binding = domains.get(density).commands['command.calculate.ratio']
            assert callable(binding.method.resolve())


def test_task_presets_and_output_roles():
    assert {key: (task.recipe, task.output) for key, task in TASKS.items()} == {
        'cbr_originals': ('originals', 'originals'), 'frank_rg': ('delivered', 'originals'),
        'dbf_csv': ('forms', 'technical'), 'banking_forms': ('forms', 'wiki'),
        'industry_apk': ('history', 'wiki'), 'escrow_history': ('history', 'wiki'),
        'kep2': ('main_workbook', 'wiki'), 'regional_mart': ('regional', 'wiki'),
    }
    for key, task in TASKS.items():
        assert key == task.id
        assert callable(resolve_task(key))
        if task.product:
            assert load_domains().get(task.product, kind='product').id == task.product

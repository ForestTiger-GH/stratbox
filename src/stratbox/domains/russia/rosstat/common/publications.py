"""Four actual publication channels and their direct standard-action methods."""
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.domains.russia.rosstat.errors.contracts.identification import METHODS_MATERIALS_IDENTIFY
from stratbox.domains.russia.rosstat.errors.contracts.publications import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_REQUEST, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, PublicationSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.rosstat.common.publication_rules import FamilyRule
from stratbox.domains.russia.rosstat.common.publication_settings import PublicationRules

RUSSIA_RULES = PublicationRules('rosstat.socioeconomic_russia', 'https://rosstat.gov.ru/compendium/document/50801', frozenset(('pdf',)),
    FamilyRule('rosstat.socioeconomic_russia', 'monthly', 'report', (("таблиц", "tables"), ("table", "tables"), ("историческ", "historical_tables"))), 'report')

PROFILE = SourceProfile("publication_identity_only", "Observed Rosstat publication family and selected physical assets.", (
    "Family discovery does not establish a complete logical table census.",
    "Publication date, measurement period and source observation time are independent.",
    "Numerical interpretation requires its own reviewed series and layout.",
    "Public due windows and authoritative revision ordering remain unqualified."), status="observed_only")

RUSSIA = author_source(PublicationSpec(id='rosstat.socioeconomic_russia', title='Socioeconomic position of Russia', landing_url='https://rosstat.gov.ru/compendium/document/50801',
    formats=frozenset(('pdf',)), frequency='monthly', issue_model='dated', publisher_id='rosstat', artifact_category='document', settings=RUSSIA_RULES, commands={
        "command.material.identify": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.identification.materials:identify"),
            RUSSIA_RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_russia'})), parameters=parameter_contracts(('format', 'issue_id')), direct_errors=METHODS_MATERIALS_IDENTIFY),
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.requests:request"),
            RUSSIA_RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_russia'})), parameters=parameter_contracts(('max_bytes', 'role')), direct_errors=METHODS_PUBLICATIONS_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.discovery:scan"),
            RUSSIA_RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_russia', 'rosstat.socioeconomic_russia.index'})), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.selection:select"),
            RUSSIA_RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_russia'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.assessment:assess"),
            RUSSIA_RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_russia'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
    }), PROFILE)

REGIONS_RULES = PublicationRules('rosstat.socioeconomic_regions', 'https://rosstat.gov.ru/folder/11109/document/13259', frozenset(('zip', 'rar')),
    FamilyRule('rosstat.socioeconomic_regions', 'monthly', 'regional_archive', (("историческ", "historical_archive"), ("таблиц", "tables"))), 'regional_archive')
REGIONS = author_source(PublicationSpec(id='rosstat.socioeconomic_regions', title='Socioeconomic position of Russian regions', landing_url='https://rosstat.gov.ru/folder/11109/document/13259',
    formats=frozenset(('zip', 'rar')), frequency='monthly', issue_model='dated', publisher_id='rosstat', artifact_category='archive', settings=REGIONS_RULES, commands={
        "command.material.identify": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.identification.materials:identify"),
            REGIONS_RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_regions'})), parameters=parameter_contracts(('format', 'issue_id')), direct_errors=METHODS_MATERIALS_IDENTIFY),
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.requests:request"),
            REGIONS_RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_regions'})), parameters=parameter_contracts(('max_bytes', 'role')), direct_errors=METHODS_PUBLICATIONS_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.discovery:scan"),
            REGIONS_RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_regions', 'rosstat.socioeconomic_regions.index'})), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.selection:select"),
            REGIONS_RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_regions'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.assessment:assess"),
            REGIONS_RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_regions'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
    }), PROFILE)

KEP2_PUBLICATION_RULES = PublicationRules('rosstat.short_term_indicators.publications', 'https://rosstat.gov.ru/compendium/document/50802', frozenset(('xlsx',)),
    FamilyRule('rosstat.short_term_indicators.publications', 'monthly', 'main_workbook', (("историческ", "historical_workbook"), ("архивный", "historical_workbook"), ("таблиц", "tables"))), 'main_workbook')
KEP2_PUBLICATION = author_source(PublicationSpec(id='rosstat.short_term_indicators.publications', title='Short-term economic indicators', landing_url='https://rosstat.gov.ru/compendium/document/50802',
    formats=frozenset(('xlsx',)), frequency='monthly', issue_model='dated', publisher_id='rosstat', artifact_category='workbook', settings=KEP2_PUBLICATION_RULES, commands={
        "command.material.identify": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.identification.materials:identify"),
            KEP2_PUBLICATION_RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators.publications'})), parameters=parameter_contracts(('format', 'issue_id')), direct_errors=METHODS_MATERIALS_IDENTIFY),
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.requests:request"),
            KEP2_PUBLICATION_RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators.publications'})), parameters=parameter_contracts(('max_bytes', 'role')), direct_errors=METHODS_PUBLICATIONS_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.discovery:scan"),
            KEP2_PUBLICATION_RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators.publications', 'rosstat.short_term_indicators.publications.index'})), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.selection:select"),
            KEP2_PUBLICATION_RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators.publications'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.assessment:assess"),
            KEP2_PUBLICATION_RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators.publications'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
    }), PROFILE)


def _population(source_id, title, landing, formats, asset, named=()):
    rules = PublicationRules(source_id, landing, formats,
        FamilyRule(source_id, 'annual', asset, named), asset)
    return author_source(PublicationSpec(id=source_id, title=title, landing_url=landing,
        formats=formats, frequency='annual', issue_model='dated', publisher_id='rosstat',
        artifact_category='workbook', settings=rules, commands={
        "command.material.identify": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.identification.materials:identify"),
            rules, Applicability(source_ids=frozenset({source_id})), parameters=parameter_contracts(('format', 'issue_id')), direct_errors=METHODS_MATERIALS_IDENTIFY),
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.requests:request"),
            rules, Applicability(source_ids=frozenset({source_id})), parameters=parameter_contracts(('max_bytes', 'role')), direct_errors=METHODS_PUBLICATIONS_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.discovery:scan"),
            rules, Applicability(source_ids=frozenset({source_id, source_id + '.index'})), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.selection:select"),
            rules, Applicability(source_ids=frozenset({source_id})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.publications.assessment:assess"),
            rules, Applicability(source_ids=frozenset({source_id})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
    }), PROFILE)


POPULATION_PUBLICATION = _population('rosstat.population_municipalities.publications',
    'Municipal population bulletin', 'https://rosstat.gov.ru/compendium/document/13282',
    frozenset(('xlsx', 'zip', 'rar')), 'population_workbook',
    (("историческ", "historical_workbook"), ("таблиц", "tables")))
POPULATION_PUBLICATION_RULES = POPULATION_PUBLICATION.settings
OPERATIONAL_PUBLICATION = _population('rosstat.population_operational.publications',
    'January municipal population estimates', 'https://rosstat.gov.ru/folder/12781',
    frozenset(('xlsx',)), 'population_operational')

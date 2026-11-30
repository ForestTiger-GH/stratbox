"""Explicit continuing report declarations; business-layout gaps stay visible."""
from stratbox.domains.frank_rg._error_contracts import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_IDENTIFY, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT, METHODS_TABLES_ALIGN, METHODS_TABLES_EXTRACT, METHODS_TABLES_INTERPRET, METHODS_TABLES_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.frank_rg.methods.publications import DeliverySettings
from stratbox.domains.frank_rg.methods.tables import TableRules

FRG_REGIONAL_ISSUANCE_DELIVERY = DeliverySettings('frg.regional.issuance')
FRG_REGIONAL_ISSUANCE_TABLES = TableRules('frg.regional.issuance')
FRG_REGIONAL_ISSUANCE = SeriesSpec(id='frg.regional.issuance', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Regional loan issuance', "reviewed_business_layout": False}),
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:scan"),
            FRG_REGIONAL_ISSUANCE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance'})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:select"),
            FRG_REGIONAL_ISSUANCE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:assess"),
            FRG_REGIONAL_ISSUANCE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:identify"),
            FRG_REGIONAL_ISSUANCE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:extract"),
            FRG_REGIONAL_ISSUANCE_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:interpret"),
            FRG_REGIONAL_ISSUANCE_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:validate"),
            FRG_REGIONAL_ISSUANCE_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:align"),
            FRG_REGIONAL_ISSUANCE_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance'})), direct_errors=METHODS_TABLES_ALIGN),
    })

FRG_REGIONAL_ISSUANCE_CARDS_DELIVERY = DeliverySettings('frg.regional.issuance_cards')
FRG_REGIONAL_ISSUANCE_CARDS_TABLES = TableRules('frg.regional.issuance_cards')
FRG_REGIONAL_ISSUANCE_CARDS = SeriesSpec(id='frg.regional.issuance_cards', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Regional credit card issuance', "reviewed_business_layout": False}),
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:scan"),
            FRG_REGIONAL_ISSUANCE_CARDS_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance_cards'})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:select"),
            FRG_REGIONAL_ISSUANCE_CARDS_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance_cards'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:assess"),
            FRG_REGIONAL_ISSUANCE_CARDS_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance_cards'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:identify"),
            FRG_REGIONAL_ISSUANCE_CARDS_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance_cards'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:extract"),
            FRG_REGIONAL_ISSUANCE_CARDS_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance_cards'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:interpret"),
            FRG_REGIONAL_ISSUANCE_CARDS_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance_cards'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:validate"),
            FRG_REGIONAL_ISSUANCE_CARDS_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance_cards'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:align"),
            FRG_REGIONAL_ISSUANCE_CARDS_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance_cards'})), direct_errors=METHODS_TABLES_ALIGN),
    })

FRG_REGIONAL_ISSUANCE_MORTGAGE_DELIVERY = DeliverySettings('frg.regional.issuance_mortgage')
FRG_REGIONAL_ISSUANCE_MORTGAGE_TABLES = TableRules('frg.regional.issuance_mortgage')
FRG_REGIONAL_ISSUANCE_MORTGAGE = SeriesSpec(id='frg.regional.issuance_mortgage', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Regional mortgage issuance', "reviewed_business_layout": False}),
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:scan"),
            FRG_REGIONAL_ISSUANCE_MORTGAGE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance_mortgage'})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:select"),
            FRG_REGIONAL_ISSUANCE_MORTGAGE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance_mortgage'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:assess"),
            FRG_REGIONAL_ISSUANCE_MORTGAGE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance_mortgage'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:identify"),
            FRG_REGIONAL_ISSUANCE_MORTGAGE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.issuance_mortgage'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:extract"),
            FRG_REGIONAL_ISSUANCE_MORTGAGE_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance_mortgage'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:interpret"),
            FRG_REGIONAL_ISSUANCE_MORTGAGE_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance_mortgage'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:validate"),
            FRG_REGIONAL_ISSUANCE_MORTGAGE_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance_mortgage'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:align"),
            FRG_REGIONAL_ISSUANCE_MORTGAGE_TABLES, Applicability(source_ids=frozenset({'frg.regional.issuance_mortgage'})), direct_errors=METHODS_TABLES_ALIGN),
    })

FRG_REGIONAL_PORTFOLIOS_DELIVERY = DeliverySettings('frg.regional.portfolios')
FRG_REGIONAL_PORTFOLIOS_TABLES = TableRules('frg.regional.portfolios')
FRG_REGIONAL_PORTFOLIOS = SeriesSpec(id='frg.regional.portfolios', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Regional loan portfolios', "reviewed_business_layout": False}),
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:scan"),
            FRG_REGIONAL_PORTFOLIOS_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.portfolios'})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:select"),
            FRG_REGIONAL_PORTFOLIOS_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.portfolios'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:assess"),
            FRG_REGIONAL_PORTFOLIOS_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.portfolios'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:identify"),
            FRG_REGIONAL_PORTFOLIOS_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.portfolios'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:extract"),
            FRG_REGIONAL_PORTFOLIOS_TABLES, Applicability(source_ids=frozenset({'frg.regional.portfolios'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:interpret"),
            FRG_REGIONAL_PORTFOLIOS_TABLES, Applicability(source_ids=frozenset({'frg.regional.portfolios'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:validate"),
            FRG_REGIONAL_PORTFOLIOS_TABLES, Applicability(source_ids=frozenset({'frg.regional.portfolios'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:align"),
            FRG_REGIONAL_PORTFOLIOS_TABLES, Applicability(source_ids=frozenset({'frg.regional.portfolios'})), direct_errors=METHODS_TABLES_ALIGN),
    })

FRG_REGIONAL_PORTFOLIOS_MORTGAGE_DELIVERY = DeliverySettings('frg.regional.portfolios_mortgage')
FRG_REGIONAL_PORTFOLIOS_MORTGAGE_TABLES = TableRules('frg.regional.portfolios_mortgage')
FRG_REGIONAL_PORTFOLIOS_MORTGAGE = SeriesSpec(id='frg.regional.portfolios_mortgage', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Regional mortgage portfolios', "reviewed_business_layout": False}),
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:scan"),
            FRG_REGIONAL_PORTFOLIOS_MORTGAGE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.portfolios_mortgage'})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:select"),
            FRG_REGIONAL_PORTFOLIOS_MORTGAGE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.portfolios_mortgage'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:assess"),
            FRG_REGIONAL_PORTFOLIOS_MORTGAGE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.portfolios_mortgage'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:identify"),
            FRG_REGIONAL_PORTFOLIOS_MORTGAGE_DELIVERY, Applicability(source_ids=frozenset({'frg.regional.portfolios_mortgage'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:extract"),
            FRG_REGIONAL_PORTFOLIOS_MORTGAGE_TABLES, Applicability(source_ids=frozenset({'frg.regional.portfolios_mortgage'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:interpret"),
            FRG_REGIONAL_PORTFOLIOS_MORTGAGE_TABLES, Applicability(source_ids=frozenset({'frg.regional.portfolios_mortgage'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:validate"),
            FRG_REGIONAL_PORTFOLIOS_MORTGAGE_TABLES, Applicability(source_ids=frozenset({'frg.regional.portfolios_mortgage'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:align"),
            FRG_REGIONAL_PORTFOLIOS_MORTGAGE_TABLES, Applicability(source_ids=frozenset({'frg.regional.portfolios_mortgage'})), direct_errors=METHODS_TABLES_ALIGN),
    })

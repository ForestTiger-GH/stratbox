"""Explicit continuing report declarations; business-layout gaps stay visible."""
from stratbox.domains.frank_rg._error_contracts import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_IDENTIFY, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT, METHODS_TABLES_ALIGN, METHODS_TABLES_EXTRACT, METHODS_TABLES_INTERPRET, METHODS_TABLES_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.frank_rg.methods.publications import DeliverySettings
from stratbox.domains.frank_rg.methods.tables import TableRules

FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY = DeliverySettings('frg.special.mortgage_refinancing')
FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES = TableRules('frg.special.mortgage_refinancing')
FRG_SPECIAL_MORTGAGE_REFINANCING = SeriesSpec(id='frg.special.mortgage_refinancing', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Mortgage refinancing', "reviewed_business_layout": False}),
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:scan"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:select"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:assess"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:identify"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:extract"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:interpret"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:validate"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:align"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), direct_errors=METHODS_TABLES_ALIGN),
    })

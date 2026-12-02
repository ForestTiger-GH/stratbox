"""frank rg / series / special / mortgage refinancing."""
from stratbox.domains.lifecycle import author_source
from stratbox.domains.frank_rg.errors.contracts.publications import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.domains.frank_rg.errors.contracts.identification import METHODS_PUBLICATIONS_IDENTIFY
from stratbox.domains.frank_rg.errors.contracts.alignment import METHODS_TABLES_ALIGN
from stratbox.domains.frank_rg.errors.contracts.tables import METHODS_TABLES_EXTRACT
from stratbox.domains.frank_rg.errors.contracts.interpretation import METHODS_TABLES_INTERPRET
from stratbox.domains.frank_rg.errors.contracts.validation import METHODS_TABLES_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.domains.frank_rg.series._common import DELIVERED_PROFILE
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.frank_rg.common.delivery_settings import DeliverySettings
from stratbox.domains.frank_rg.common.layouts import TableRules


FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY = DeliverySettings('frg.special.mortgage_refinancing')


FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES = TableRules('frg.special.mortgage_refinancing')


FRG_SPECIAL_MORTGAGE_REFINANCING = author_source(SeriesSpec(id='frg.special.mortgage_refinancing', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Mortgage refinancing', "reviewed_business_layout": False}),
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications.inventory:scan"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications.selection:select"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications.assessment:assess"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.identification.workbooks:identify"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables.extraction:extract"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.interpretation.cells:interpret"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.validation.observations:validate"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.alignment.observations:align"),
            FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES, Applicability(source_ids=frozenset({'frg.special.mortgage_refinancing'})), direct_errors=METHODS_TABLES_ALIGN),
    }), DELIVERED_PROFILE)

"""Build the common delivered workbook commands from an explicit series declaration."""
from stratbox.actions.model.domains import Applicability, CommandSpec
from stratbox.domains.russia.frank_rg.errors.contracts.publications import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.domains.russia.frank_rg.errors.contracts.identification import METHODS_PUBLICATIONS_IDENTIFY
from stratbox.domains.russia.frank_rg.errors.contracts.alignment import METHODS_TABLES_ALIGN
from stratbox.domains.russia.frank_rg.errors.contracts.tables import METHODS_TABLES_EXTRACT
from stratbox.domains.russia.frank_rg.errors.contracts.interpretation import METHODS_TABLES_INTERPRET
from stratbox.domains.russia.frank_rg.errors.contracts.validation import METHODS_TABLES_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.methods import MethodRef


def delivery_commands(series_id, publication, table):
    return {
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.russia.frank_rg.methods.publications.inventory:scan"),
            publication, Applicability(source_ids=frozenset({series_id})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.russia.frank_rg.methods.publications.selection:select"),
            publication, Applicability(source_ids=frozenset({series_id})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.russia.frank_rg.methods.publications.assessment:assess"),
            publication, Applicability(source_ids=frozenset({series_id})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.russia.frank_rg.methods.identification.workbooks:identify"),
            publication, Applicability(source_ids=frozenset({series_id})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.russia.frank_rg.methods.tables.extraction:extract"),
            table, Applicability(source_ids=frozenset({series_id})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.russia.frank_rg.methods.interpretation.cells:interpret"),
            table, Applicability(source_ids=frozenset({series_id})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.russia.frank_rg.methods.validation.observations:validate"),
            table, Applicability(source_ids=frozenset({series_id})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.russia.frank_rg.methods.alignment.observations:align"),
            table, Applicability(source_ids=frozenset({series_id})), direct_errors=METHODS_TABLES_ALIGN),
    }

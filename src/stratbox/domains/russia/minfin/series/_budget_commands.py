"""Build the common budget table commands from an explicit series declaration."""
from stratbox.actions.model.domains import Applicability, CommandSpec
from stratbox.domains.russia.minfin.errors.contracts.alignment import METHODS_BUDGET_ALIGN
from stratbox.domains.russia.minfin.errors.contracts.tables import METHODS_BUDGET_EXTRACT
from stratbox.domains.russia.minfin.errors.contracts.interpretation import METHODS_BUDGET_INTERPRET
from stratbox.domains.russia.minfin.errors.contracts.validation import METHODS_BUDGET_VALIDATE
from stratbox.domains.russia.minfin.errors.contracts.publications import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.methods import MethodRef


def budget_commands(series_id, publication, table):
    return {
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.publications.requests:prepare_request"), publication, Applicability(), parameters=parameter_contracts(('role', 'url')), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.publications.discovery:scan"), publication, Applicability(), parameters=parameter_contracts(('url',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.publications.selection:select"), publication, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.publications.assessment:assess"), publication, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.tables.budget:extract"), table, Applicability(source_ids={series_id}), parameters=parameter_contracts(('sheet',)), direct_errors=METHODS_BUDGET_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.interpretation.budget:interpret"), table, Applicability(source_ids={series_id}), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_BUDGET_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.validation.budget:validate"), table, Applicability(source_ids={series_id}), direct_errors=METHODS_BUDGET_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.alignment.budget:align"), table, Applicability(source_ids={series_id}), direct_errors=METHODS_BUDGET_ALIGN),
    }

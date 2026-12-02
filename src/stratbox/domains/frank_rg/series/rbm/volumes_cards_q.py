"""frank rg / series / rbm / volumes cards q."""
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


FRG_RBM_VOLUMES_CARDS_Q_DELIVERY = DeliverySettings('frg.rbm.volumes_cards_q')


FRG_RBM_VOLUMES_CARDS_Q_TABLES = TableRules('frg.rbm.volumes_cards_q')


FRG_RBM_VOLUMES_CARDS_Q = author_source(SeriesSpec(id='frg.rbm.volumes_cards_q', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Credit card volumes with Q marker', "reviewed_business_layout": False}),
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications.inventory:scan"),
            FRG_RBM_VOLUMES_CARDS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications.selection:select"),
            FRG_RBM_VOLUMES_CARDS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications.assessment:assess"),
            FRG_RBM_VOLUMES_CARDS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.identification.workbooks:identify"),
            FRG_RBM_VOLUMES_CARDS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables.extraction:extract"),
            FRG_RBM_VOLUMES_CARDS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.interpretation.cells:interpret"),
            FRG_RBM_VOLUMES_CARDS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.validation.observations:validate"),
            FRG_RBM_VOLUMES_CARDS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.alignment.observations:align"),
            FRG_RBM_VOLUMES_CARDS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), direct_errors=METHODS_TABLES_ALIGN),
    }), DELIVERED_PROFILE)

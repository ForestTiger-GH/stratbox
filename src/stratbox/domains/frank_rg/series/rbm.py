"""Explicit continuing report declarations; business-layout gaps stay visible."""
from stratbox.domains.frank_rg._error_contracts import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_IDENTIFY, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT, METHODS_TABLES_ALIGN, METHODS_TABLES_EXTRACT, METHODS_TABLES_INTERPRET, METHODS_TABLES_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.frank_rg.methods.publications import DeliverySettings
from stratbox.domains.frank_rg.methods.tables import TableRules

FRG_RBM_PORTFOLIOS_Q_DELIVERY = DeliverySettings('frg.rbm.portfolios_q')
FRG_RBM_PORTFOLIOS_Q_TABLES = TableRules('frg.rbm.portfolios_q')
FRG_RBM_PORTFOLIOS_Q = SeriesSpec(id='frg.rbm.portfolios_q', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Loan portfolios with Q marker', "reviewed_business_layout": False}),
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:scan"),
            FRG_RBM_PORTFOLIOS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.portfolios_q'})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:select"),
            FRG_RBM_PORTFOLIOS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.portfolios_q'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:assess"),
            FRG_RBM_PORTFOLIOS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.portfolios_q'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:identify"),
            FRG_RBM_PORTFOLIOS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.portfolios_q'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:extract"),
            FRG_RBM_PORTFOLIOS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.portfolios_q'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:interpret"),
            FRG_RBM_PORTFOLIOS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.portfolios_q'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:validate"),
            FRG_RBM_PORTFOLIOS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.portfolios_q'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:align"),
            FRG_RBM_PORTFOLIOS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.portfolios_q'})), direct_errors=METHODS_TABLES_ALIGN),
    })

FRG_RBM_VOLUMES_CARDS_Q_DELIVERY = DeliverySettings('frg.rbm.volumes_cards_q')
FRG_RBM_VOLUMES_CARDS_Q_TABLES = TableRules('frg.rbm.volumes_cards_q')
FRG_RBM_VOLUMES_CARDS_Q = SeriesSpec(id='frg.rbm.volumes_cards_q', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Credit card volumes with Q marker', "reviewed_business_layout": False}),
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:scan"),
            FRG_RBM_VOLUMES_CARDS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:select"),
            FRG_RBM_VOLUMES_CARDS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:assess"),
            FRG_RBM_VOLUMES_CARDS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:identify"),
            FRG_RBM_VOLUMES_CARDS_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:extract"),
            FRG_RBM_VOLUMES_CARDS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:interpret"),
            FRG_RBM_VOLUMES_CARDS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:validate"),
            FRG_RBM_VOLUMES_CARDS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:align"),
            FRG_RBM_VOLUMES_CARDS_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_cards_q'})), direct_errors=METHODS_TABLES_ALIGN),
    })

FRG_RBM_VOLUMES_Q_DELIVERY = DeliverySettings('frg.rbm.volumes_q')
FRG_RBM_VOLUMES_Q_TABLES = TableRules('frg.rbm.volumes_q')
FRG_RBM_VOLUMES_Q = SeriesSpec(id='frg.rbm.volumes_q', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Loan volumes with Q marker', "reviewed_business_layout": False}),
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:scan"),
            FRG_RBM_VOLUMES_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_q'})), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:select"),
            FRG_RBM_VOLUMES_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_q'})), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:assess"),
            FRG_RBM_VOLUMES_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_q'})), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:identify"),
            FRG_RBM_VOLUMES_Q_DELIVERY, Applicability(source_ids=frozenset({'frg.rbm.volumes_q'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_PUBLICATIONS_IDENTIFY),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:extract"),
            FRG_RBM_VOLUMES_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_q'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:interpret"),
            FRG_RBM_VOLUMES_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_q'})), parameters=parameter_contracts(('issue_id', 'table_rules')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:validate"),
            FRG_RBM_VOLUMES_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_q'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.tables:align"),
            FRG_RBM_VOLUMES_Q_TABLES, Applicability(source_ids=frozenset({'frg.rbm.volumes_q'})), direct_errors=METHODS_TABLES_ALIGN),
    })

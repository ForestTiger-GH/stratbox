"""Explicit metadata-only manifest for common error definitions."""
from stratbox.shared.errors.definitions.acceptance import DEFINITIONS as _acceptance
from stratbox.shared.errors.definitions.acquisition import DEFINITIONS as _acquisition
from stratbox.shared.errors.definitions.admission import DEFINITIONS as _admission
from stratbox.shared.errors.definitions.analysis import DEFINITIONS as _analysis
from stratbox.shared.errors.definitions.applicability import DEFINITIONS as _applicability
from stratbox.shared.errors.definitions.archive import DEFINITIONS as _archive
from stratbox.shared.errors.definitions.artifact import DEFINITIONS as _artifact
from stratbox.shared.errors.definitions.assessment import DEFINITIONS as _assessment
from stratbox.shared.errors.definitions.binding import DEFINITIONS as _binding
from stratbox.shared.errors.definitions.budget import DEFINITIONS as _budget
from stratbox.shared.errors.definitions.build import DEFINITIONS as _build
from stratbox.shared.errors.definitions.calculation import DEFINITIONS as _calculation
from stratbox.shared.errors.definitions.cascade import DEFINITIONS as _cascade
from stratbox.shared.errors.definitions.catalog import DEFINITIONS as _catalog
from stratbox.shared.errors.definitions.cells import DEFINITIONS as _cells
from stratbox.shared.errors.definitions.codec import DEFINITIONS as _codec
from stratbox.shared.errors.definitions.collection import DEFINITIONS as _collection
from stratbox.shared.errors.definitions.command import DEFINITIONS as _command
from stratbox.shared.errors.definitions.comparison import DEFINITIONS as _comparison
from stratbox.shared.errors.definitions.completion import DEFINITIONS as _completion
from stratbox.shared.errors.definitions.coverage import DEFINITIONS as _coverage
from stratbox.shared.errors.definitions.csv import DEFINITIONS as _csv
from stratbox.shared.errors.definitions.dataframe import DEFINITIONS as _dataframe
from stratbox.shared.errors.definitions.dataset import DEFINITIONS as _dataset
from stratbox.shared.errors.definitions.dbf import DEFINITIONS as _dbf
from stratbox.shared.errors.definitions.definition import DEFINITIONS as _definition
from stratbox.shared.errors.definitions.diagnostic import DEFINITIONS as _diagnostic
from stratbox.shared.errors.definitions.document import DEFINITIONS as _document
from stratbox.shared.errors.definitions.domain import DEFINITIONS as _domain
from stratbox.shared.errors.definitions.effect import DEFINITIONS as _effect
from stratbox.shared.errors.definitions.evidence import DEFINITIONS as _evidence
from stratbox.shared.errors.definitions.execution import DEFINITIONS as _execution
from stratbox.shared.errors.definitions.forecast import DEFINITIONS as _forecast
from stratbox.shared.errors.definitions.format import DEFINITIONS as _format
from stratbox.shared.errors.definitions.formula import DEFINITIONS as _formula
from stratbox.shared.errors.definitions.geography import DEFINITIONS as _geography
from stratbox.shared.errors.definitions.graph import DEFINITIONS as _graph
from stratbox.shared.errors.definitions.history import DEFINITIONS as _history
from stratbox.shared.errors.definitions.http import DEFINITIONS as _http
from stratbox.shared.errors.definitions.identity import DEFINITIONS as _identity
from stratbox.shared.errors.definitions.input import DEFINITIONS as _input
from stratbox.shared.errors.definitions.inspection import DEFINITIONS as _inspection
from stratbox.shared.errors.definitions.intent import DEFINITIONS as _intent
from stratbox.shared.errors.definitions.internal import DEFINITIONS as _internal
from stratbox.shared.errors.definitions.invocation import DEFINITIONS as _invocation
from stratbox.shared.errors.definitions.iteration import DEFINITIONS as _iteration
from stratbox.shared.errors.definitions.journal import DEFINITIONS as _journal
from stratbox.shared.errors.definitions.json import DEFINITIONS as _json
from stratbox.shared.errors.definitions.label import DEFINITIONS as _label
from stratbox.shared.errors.definitions.lineage import DEFINITIONS as _lineage
from stratbox.shared.errors.definitions.machine import DEFINITIONS as _machine
from stratbox.shared.errors.definitions.maintenance import DEFINITIONS as _maintenance
from stratbox.shared.errors.definitions.map import DEFINITIONS as _map
from stratbox.shared.errors.definitions.mapping import DEFINITIONS as _mapping
from stratbox.shared.errors.definitions.material import DEFINITIONS as _material
from stratbox.shared.errors.definitions.metadata import DEFINITIONS as _metadata
from stratbox.shared.errors.definitions.method import DEFINITIONS as _method
from stratbox.shared.errors.definitions.notification import DEFINITIONS as _notification
from stratbox.shared.errors.definitions.observation import DEFINITIONS as _observation
from stratbox.shared.errors.definitions.observations import DEFINITIONS as _observations
from stratbox.shared.errors.definitions.operation import DEFINITIONS as _operation
from stratbox.shared.errors.definitions.output import DEFINITIONS as _output
from stratbox.shared.errors.definitions.parameter import DEFINITIONS as _parameter
from stratbox.shared.errors.definitions.plan import DEFINITIONS as _plan
from stratbox.shared.errors.definitions.port import DEFINITIONS as _port
from stratbox.shared.errors.definitions.predicate import DEFINITIONS as _predicate
from stratbox.shared.errors.definitions.prepare import DEFINITIONS as _prepare
from stratbox.shared.errors.definitions.processing import DEFINITIONS as _processing
from stratbox.shared.errors.definitions.product import DEFINITIONS as _product
from stratbox.shared.errors.definitions.product_lifecycle import DEFINITIONS as _product_lifecycle
from stratbox.shared.errors.definitions.profile import DEFINITIONS as _profile
from stratbox.shared.errors.definitions.provider import DEFINITIONS as _provider
from stratbox.shared.errors.definitions.publication import DEFINITIONS as _publication
from stratbox.shared.errors.definitions.qualification import DEFINITIONS as _qualification
from stratbox.shared.errors.definitions.ratio import DEFINITIONS as _ratio
from stratbox.shared.errors.definitions.readiness import DEFINITIONS as _readiness
from stratbox.shared.errors.definitions.recipe import DEFINITIONS as _recipe
from stratbox.shared.errors.definitions.recovery import DEFINITIONS as _recovery
from stratbox.shared.errors.definitions.reference import DEFINITIONS as _reference
from stratbox.shared.errors.definitions.regional_mart import DEFINITIONS as _regional_mart
from stratbox.shared.errors.definitions.release import DEFINITIONS as _release
from stratbox.shared.errors.definitions.request import DEFINITIONS as _request
from stratbox.shared.errors.definitions.resource import DEFINITIONS as _resource
from stratbox.shared.errors.definitions.reuse import DEFINITIONS as _reuse
from stratbox.shared.errors.definitions.rule import DEFINITIONS as _rule
from stratbox.shared.errors.definitions.scientific import DEFINITIONS as _scientific
from stratbox.shared.errors.definitions.scope import DEFINITIONS as _scope
from stratbox.shared.errors.definitions.sdk import DEFINITIONS as _sdk
from stratbox.shared.errors.definitions.selection import DEFINITIONS as _selection
from stratbox.shared.errors.definitions.source import DEFINITIONS as _source
from stratbox.shared.errors.definitions.source_changes import DEFINITIONS as _source_changes
from stratbox.shared.errors.definitions.source_state import DEFINITIONS as _source_state
from stratbox.shared.errors.definitions.stage import DEFINITIONS as _stage
from stratbox.shared.errors.definitions.storage import DEFINITIONS as _storage
from stratbox.shared.errors.definitions.table import DEFINITIONS as _table
from stratbox.shared.errors.definitions.timeseries import DEFINITIONS as _timeseries
from stratbox.shared.errors.definitions.validation import DEFINITIONS as _validation
from stratbox.shared.errors.definitions.value import DEFINITIONS as _value
from stratbox.shared.errors.definitions.view import DEFINITIONS as _view
from stratbox.shared.errors.definitions.workbook import DEFINITIONS as _workbook
from stratbox.shared.errors.definitions.xml import DEFINITIONS as _xml

from stratbox.shared.errors.definitions.calendar import DEFINITIONS as _calendar
from stratbox.shared.errors.definitions.expectation import DEFINITIONS as _expectation
from stratbox.shared.errors.definitions.lifecycle_membership import DEFINITIONS as _lifecycle_membership

DEFINITIONS = (
    *_calendar,
    *_expectation,
    *_lifecycle_membership,
    *_regional_mart,
    *_evidence,
    *_acceptance,
    *_acquisition,
    *_admission,
    *_analysis,
    *_applicability,
    *_archive,
    *_artifact,
    *_assessment,
    *_binding,
    *_budget,
    *_build,
    *_calculation,
    *_cascade,
    *_catalog,
    *_cells,
    *_codec,
    *_collection,
    *_command,
    *_comparison,
    *_completion,
    *_coverage,
    *_csv,
    *_dataframe,
    *_dataset,
    *_dbf,
    *_definition,
    *_diagnostic,
    *_document,
    *_domain,
    *_effect,
    *_execution,
    *_forecast,
    *_format,
    *_formula,
    *_geography,
    *_graph,
    *_history,
    *_http,
    *_identity,
    *_input,
    *_inspection,
    *_intent,
    *_internal,
    *_invocation,
    *_iteration,
    *_journal,
    *_json,
    *_label,
    *_lineage,
    *_machine,
    *_maintenance,
    *_map,
    *_mapping,
    *_material,
    *_metadata,
    *_method,
    *_notification,
    *_observation,
    *_observations,
    *_operation,
    *_output,
    *_parameter,
    *_plan,
    *_port,
    *_predicate,
    *_prepare,
    *_processing,
    *_product,
    *_product_lifecycle,
    *_profile,
    *_provider,
    *_publication,
    *_qualification,
    *_ratio,
    *_readiness,
    *_recipe,
    *_recovery,
    *_reference,
    *_release,
    *_request,
    *_resource,
    *_reuse,
    *_rule,
    *_scientific,
    *_scope,
    *_sdk,
    *_selection,
    *_source,
    *_source_changes,
    *_source_state,
    *_stage,
    *_storage,
    *_table,
    *_timeseries,
    *_validation,
    *_value,
    *_view,
    *_workbook,
    *_xml,
)

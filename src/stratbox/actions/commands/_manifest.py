"""Explicit enumeration; individual modules own each definition."""
from stratbox.actions.commands.request.prepare import DEFINITION as _0
from stratbox.actions.commands.material.list import DEFINITION as _1
from stratbox.actions.commands.material.fetch import DEFINITION as _2
from stratbox.actions.commands.material.receive import DEFINITION as _3
from stratbox.actions.commands.material.select import DEFINITION as _4
from stratbox.actions.commands.material.read import DEFINITION as _5
from stratbox.actions.commands.material.inspect import DEFINITION as _6
from stratbox.actions.commands.material.identify import DEFINITION as _7
from stratbox.actions.commands.publication.scan import DEFINITION as _8
from stratbox.actions.commands.issue.select import DEFINITION as _9
from stratbox.actions.commands.source.assess import DEFINITION as _10
from stratbox.actions.commands.archive.inspect import DEFINITION as _11
from stratbox.actions.commands.archive.select import DEFINITION as ARCHIVE_SELECT
from stratbox.actions.commands.archive.unpack import DEFINITION as _12
from stratbox.actions.commands.archive.pack import DEFINITION as _13
from stratbox.actions.commands.workbook.decode import DEFINITION as _14
from stratbox.actions.commands.document.decode import DEFINITION as _15
from stratbox.actions.commands.json.decode import DEFINITION as _16
from stratbox.actions.commands.csv.decode import DEFINITION as _17
from stratbox.actions.commands.dbf.decode import DEFINITION as _18
from stratbox.actions.commands.dbf.export_csv import DEFINITION as _19
from stratbox.actions.commands.document.convert import DEFINITION as _20
from stratbox.actions.commands.source.state.read import DEFINITION as _21
from stratbox.actions.commands.processing.assess import DEFINITION as _22
from stratbox.actions.commands.publication.transcribe import DEFINITION as _23
from stratbox.actions.commands.table.extract import DEFINITION as _24
from stratbox.actions.commands.table.interpret import DEFINITION as _25
from stratbox.actions.commands.observations.validate import DEFINITION as _26
from stratbox.actions.commands.observations.align import DEFINITION as _27
from stratbox.actions.commands.observations.merge import DEFINITION as _28
from stratbox.actions.commands.observations.select import DEFINITION as _29
from stratbox.actions.commands.observations.resolve_revisions import DEFINITION as _30
from stratbox.actions.commands.observations.compare import DEFINITION as _31
from stratbox.actions.commands.dataset.query import DEFINITION as _32
from stratbox.actions.commands.timeseries.partition import DEFINITION as _33
from stratbox.actions.commands.timeseries.prepare import DEFINITION as _34
from stratbox.actions.commands.timeseries.validate import DEFINITION as _35
from stratbox.actions.commands.timeseries.adjust import DEFINITION as _36
from stratbox.actions.commands.timeseries.diagnose import DEFINITION as _37
from stratbox.actions.commands.calculate.change import DEFINITION as _38
from stratbox.actions.commands.calculate.ratio import DEFINITION as _39
from stratbox.actions.commands.calculate.index import DEFINITION as _40
from stratbox.actions.commands.calculate.flow import DEFINITION as _41
from stratbox.actions.commands.calculate.formula import DEFINITION as _42
from stratbox.actions.commands.model.inputs import DEFINITION as _43
from stratbox.actions.commands.constraints.build import DEFINITION as _44
from stratbox.actions.commands.bounds.propagate import DEFINITION as _45
from stratbox.actions.commands.facts.inherit import DEFINITION as _46
from stratbox.actions.commands.facts.reconcile import DEFINITION as _47
from stratbox.actions.commands.model.compile import DEFINITION as _48
from stratbox.actions.commands.model.feasibility import DEFINITION as _49
from stratbox.actions.commands.bounds.optimize import DEFINITION as _50
from stratbox.actions.commands.values.certify import DEFINITION as _51
from stratbox.actions.commands.observations.assemble import DEFINITION as _52
from stratbox.actions.commands.view.prepare import DEFINITION as _53
from stratbox.actions.commands.product.render import DEFINITION as _54
from stratbox.actions.commands.value.encode import DEFINITION as _55
from stratbox.actions.commands.value.decode import DEFINITION as _56
from stratbox.actions.commands.artifact.commit import DEFINITION as _57
from stratbox.actions.commands.artifact.materialize import DEFINITION as _58
from stratbox.actions.commands.artifact.reconcile import DEFINITION as _59
from stratbox.actions.commands.dataset.ingest import DEFINITION as _60
from stratbox.actions.commands.release.assemble import DEFINITION as _61
from stratbox.actions.commands.release.publish import DEFINITION as _62
from stratbox.actions.commands.material.maintenance_plan import DEFINITION as _63
from stratbox.actions.commands.material.maintenance_apply import DEFINITION as _64
from stratbox.actions.commands.notification.prepare import DEFINITION as _65
from stratbox.actions.commands.notification.deliver import DEFINITION as _66
from stratbox.actions.commands.notification.reconcile import DEFINITION as _67

from stratbox.actions.commands.lifecycle.observe_change import DEFINITION as _68

from stratbox.actions.commands.product.qualify import DEFINITION as _69
from stratbox.actions.commands.product.seal import DEFINITION as _70
from stratbox.actions.commands.release.prepare import DEFINITION as _71
from stratbox.actions.commands.release.replace import DEFINITION as _72
from stratbox.actions.commands.release.withdraw import DEFINITION as _73
from stratbox.actions.commands.release.reconcile import DEFINITION as _74
from stratbox.actions.commands.delivery.prepare import DEFINITION as _75
from stratbox.actions.commands.delivery.apply import DEFINITION as _76
from stratbox.actions.commands.delivery.reconcile import DEFINITION as _77
from stratbox.actions.commands.delivery.aggregate import DEFINITION as _78

from stratbox.actions.commands.product.bind import DEFINITION as _79

from stratbox.actions.commands.release.materialize_manifest import DEFINITION as _80
from stratbox.actions.commands.regional_mart.admit_inputs import DEFINITION as ADMIT
from stratbox.actions.commands.regional_mart.assemble import DEFINITION as ASSEMBLE
from stratbox.actions.commands.regional_mart.render import DEFINITION as RENDER
from stratbox.actions.commands.regional_mart.verify import DEFINITION as VERIFY

from stratbox.actions.commands.coverage.observe import DEFINITION as _COVERAGE_OBSERVE

from stratbox.actions.commands.product.representation_coverage import DEFINITION as _REPRESENTATION_COVERAGE

from stratbox.actions.commands.timeseries.aggregate import DEFINITION as AGGREGATE_PERIODS

from stratbox.actions.commands.rosstat.population import DEFINITION as POPULATION_RECORDS

from stratbox.actions.commands.technical.restore_dbf import DEFINITION as TECHNICAL_RESTORE_DBF
from stratbox.actions.commands.records.open import DEFINITION as RECORDS_OPEN
from stratbox.actions.commands.universe.integrate import DEFINITION as UNIVERSE_INTEGRATE
from stratbox.actions.commands.universe.slice import DEFINITION as UNIVERSE_SLICE
from stratbox.actions.commands.universe.derive import DEFINITION as UNIVERSE_DERIVE
from stratbox.actions.commands.comparison.prepare import DEFINITION as COMPARISON_PREPARE
from stratbox.actions.commands.delivery.files import DEFINITION as DELIVERY_FILES
from stratbox.actions.commands.delivery.zip import DEFINITION as DELIVERY_ZIP

from stratbox.actions.commands.records.encode import DEFINITION as RECORDS_ENCODE
from stratbox.actions.commands.records.commit import DEFINITION as RECORDS_COMMIT
from stratbox.actions.commands.records.reconstruct import DEFINITION as RECORDS_RECONSTRUCT

from stratbox.actions.commands.inventory.inspect import DEFINITION as INVENTORY_INSPECT

from stratbox.actions.commands.records.validate import DEFINITION as RECORDS_VALIDATE

from stratbox.actions.commands.product.verify import DEFINITION as VERIFY_PRODUCT

from stratbox.actions.commands.observations.standardise import DEFINITION as STANDARDISE

from stratbox.actions.commands.readables.open import DEFINITION as OPEN_TRANSCRIPTION

from stratbox.actions.commands.marts.macro import DEFINITION as _MART_0
from stratbox.actions.commands.marts.regional import DEFINITION as _MART_1

from stratbox.actions.commands.publication.state.read import DEFINITION as PUBLICATION_0
from stratbox.actions.commands.publication.record import DEFINITION as PUBLICATION_1
from stratbox.actions.commands.publication.render_readable import DEFINITION as PUBLICATION_2

DEFINITIONS = (PUBLICATION_0, PUBLICATION_1, PUBLICATION_2, _MART_0, _MART_1,
    OPEN_TRANSCRIPTION,
    STANDARDISE,
    VERIFY_PRODUCT,
    RECORDS_VALIDATE,
    INVENTORY_INSPECT,
    RECORDS_ENCODE,
    RECORDS_COMMIT,
    RECORDS_RECONSTRUCT,
    TECHNICAL_RESTORE_DBF,
    RECORDS_OPEN,
    UNIVERSE_INTEGRATE,
    UNIVERSE_SLICE,
    UNIVERSE_DERIVE,
    COMPARISON_PREPARE,
    DELIVERY_FILES,
    DELIVERY_ZIP,
    POPULATION_RECORDS, AGGREGATE_PERIODS, _0, _1, _2, _3, _4, _5, _6, _7, _8, _9, _10, _11, _12, _13, _14, _15, _16, _17, _18, _19, _20, _21, _22, _23, _24, _25, _26, _27, _28, _29, _30, _31, _32, _33, _34, _35, _36, _37, _38, _39, _40, _41, _42, _43, _44, _45, _46, _47, _48, _49, _50, _51, _52, _53, _54, _55, _56, _57, _58, _59, _60, _61, _62, _63, _64, _65, _66, _67, _68, _69, _70, _71, _72, _73, _74, _75, _76, _77, _78, _79, _80,
    ADMIT, ASSEMBLE, RENDER, VERIFY, _COVERAGE_OBSERVE, ARCHIVE_SELECT, _REPRESENTATION_COVERAGE)

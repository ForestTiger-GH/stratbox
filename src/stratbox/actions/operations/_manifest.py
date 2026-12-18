"""Explicit enumeration; individual modules own each definition."""
from stratbox.actions.operations.source.check import DEFINITION as _0
from stratbox.actions.operations.material.acquire import DEFINITION as _1
from stratbox.actions.operations.material.acquire_http import DEFINITION as _2
from stratbox.actions.operations.material.acquire_file import DEFINITION as _3
from stratbox.actions.operations.material.receive import DEFINITION as _4
from stratbox.actions.operations.series.extract_workbook import DEFINITION as _5
from stratbox.actions.operations.series.extract_document import DEFINITION as _6
from stratbox.actions.operations.series.extract_structured.json import DEFINITION as _7
from stratbox.actions.operations.series.extract_structured.csv import DEFINITION as _8
from stratbox.actions.operations.series.extract_structured.dbf import DEFINITION as _9
from stratbox.actions.operations.timeseries.adjust import DEFINITION as _10
from stratbox.actions.operations.calculation.apply_table import DEFINITION as _11
from stratbox.actions.operations.constraints.restore import DEFINITION as _12
from stratbox.actions.operations.product.retain import DEFINITION as _13
from stratbox.actions.operations.release.publish import DEFINITION as _14
from stratbox.actions.operations.series.acquire import DEFINITION as _15
from stratbox.actions.operations.series.extract_any import DEFINITION as _16
from stratbox.actions.operations.series.extract_archive import DEFINITION as _17
from stratbox.actions.operations.series.extract_structured.definition import DEFINITION as _18
from stratbox.actions.operations.observations.merge import DEFINITION as _19
from stratbox.actions.operations.observations.validate import DEFINITION as _20
from stratbox.actions.operations.observations.align import DEFINITION as _21
from stratbox.actions.operations.dataset.retain import DEFINITION as _22
from stratbox.actions.operations.dataset.ingest import DEFINITION as _23
from stratbox.actions.operations.calculate.change import DEFINITION as _24
from stratbox.actions.operations.calculate.ratio import DEFINITION as _25
from stratbox.actions.operations.calculate.formula import DEFINITION as _26
from stratbox.actions.operations.calculate.index import DEFINITION as _27
from stratbox.actions.operations.calculate.flow import DEFINITION as _28
from stratbox.actions.operations.archive.retain import DEFINITION as _29
from stratbox.actions.operations.dbf.export_csv import DEFINITION as _30
from stratbox.actions.operations.observations.history import DEFINITION as _31

from stratbox.actions.operations.processing.apply import DEFINITION as _32

from stratbox.actions.operations.product.build import DEFINITION as _33
from stratbox.actions.operations.delivery.deliver import DEFINITION as _34

from stratbox.actions.operations.product.member import DEFINITION as _35
from stratbox.actions.operations.regional_mart.admit_inputs import DEFINITION as ADMIT_INPUTS
from stratbox.actions.operations.regional_mart.assemble import DEFINITION as ASSEMBLE_MATRIX
from stratbox.actions.operations.regional_mart.retain_bundle import DEFINITION as RETAIN_BUNDLE

from stratbox.actions.operations.product.prepare import DEFINITION as PREPARE_PRODUCT
from stratbox.actions.operations.product.representation_coverage import DEFINITION as REPRESENTATION_COVERAGE

from stratbox.actions.operations.artifact.materialize import DEFINITION as MATERIALIZE_ARTIFACT

from stratbox.actions.operations.timeseries.aggregate import DEFINITION as AGGREGATE_PERIODS

from stratbox.actions.operations.rosstat.population import DEFINITION as POPULATION_RECORDS

DEFINITIONS = (POPULATION_RECORDS, AGGREGATE_PERIODS, _0, _1, _2, _3, _4, _5, _6, _7, _8, _9, _10, _11, _12, _13, _14, _15, _16, _17, _18, _19, _20, _21, _22, _23, _24, _25, _26, _27, _28, _29, _30, _31, _32, _33, _34, _35,
    ADMIT_INPUTS, ASSEMBLE_MATRIX, RETAIN_BUNDLE, PREPARE_PRODUCT, REPRESENTATION_COVERAGE, MATERIALIZE_ARTIFACT)

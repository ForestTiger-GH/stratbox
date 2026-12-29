"""Explicit enumeration; individual modules own each definition."""
from stratbox.actions.operations.external.source.check import DEFINITION as _0
from stratbox.actions.operations.originals.material.acquire import DEFINITION as _1
from stratbox.actions.operations.originals.material.acquire_http import DEFINITION as _2
from stratbox.actions.operations.originals.material.acquire_file import DEFINITION as _3
from stratbox.actions.operations.originals.material.receive import DEFINITION as _4
from stratbox.actions.operations.records.extraction.workbook import DEFINITION as _5
from stratbox.actions.operations.records.extraction.document import DEFINITION as _6
from stratbox.actions.operations.records.extraction.structured.json import DEFINITION as _7
from stratbox.actions.operations.records.extraction.structured.csv import DEFINITION as _8
from stratbox.actions.operations.records.extraction.structured.dbf import DEFINITION as _9
from stratbox.actions.operations.calculations.timeseries.adjust import DEFINITION as _10
from stratbox.actions.operations.calculations.timeseries.adjust_table import DEFINITION as _11
from stratbox.actions.operations.calculations.constraints.restore import DEFINITION as _12
from stratbox.actions.operations.wiki.product.retain import DEFINITION as _13
from stratbox.actions.operations.wiki.release.publish import DEFINITION as _14
from stratbox.actions.operations.originals.series.acquire import DEFINITION as _15
from stratbox.actions.operations.records.extraction.select import DEFINITION as _16
from stratbox.actions.operations.records.extraction.archive import DEFINITION as _17
from stratbox.actions.operations.records.extraction.structured.select import DEFINITION as _18
from stratbox.actions.operations.records.assembly.merge import DEFINITION as _19
from stratbox.actions.operations.records.validation.observations import DEFINITION as _20
from stratbox.actions.operations.records.harmonisation.observations import DEFINITION as _21
from stratbox.actions.operations.processing.dataset.retain import DEFINITION as _22
from stratbox.actions.operations.processing.dataset.ingest import DEFINITION as _23
from stratbox.actions.operations.calculations.change import DEFINITION as _24
from stratbox.actions.operations.calculations.ratio import DEFINITION as _25
from stratbox.actions.operations.calculations.formula import DEFINITION as _26
from stratbox.actions.operations.calculations.index import DEFINITION as _27
from stratbox.actions.operations.calculations.flow import DEFINITION as _28
from stratbox.actions.operations.delivery.archive.retain import DEFINITION as _29
from stratbox.actions.operations.technical.dbf.export_csv import DEFINITION as _30
from stratbox.actions.operations.records.selection.history import DEFINITION as _31

from stratbox.actions.operations.processing.apply import DEFINITION as _32

from stratbox.actions.operations.wiki.product.build import DEFINITION as _33
from stratbox.actions.operations.delivery.deliver import DEFINITION as _34

from stratbox.actions.operations.wiki.product.member import DEFINITION as _35
from stratbox.actions.operations.wiki.regional_mart.admit_inputs import DEFINITION as ADMIT_INPUTS
from stratbox.actions.operations.wiki.regional_mart.assemble import DEFINITION as ASSEMBLE_MATRIX
from stratbox.actions.operations.wiki.regional_mart.retain_bundle import DEFINITION as RETAIN_BUNDLE

from stratbox.actions.operations.wiki.product.prepare import DEFINITION as PREPARE_PRODUCT
from stratbox.actions.operations.wiki.product.coverage import DEFINITION as REPRESENTATION_COVERAGE

from stratbox.actions.operations.delivery.artifact.materialize import DEFINITION as MATERIALIZE_ARTIFACT

from stratbox.actions.operations.calculations.timeseries.aggregate import DEFINITION as AGGREGATE_PERIODS

from stratbox.actions.operations.records.extraction.population import DEFINITION as POPULATION_RECORDS

from stratbox.actions.operations.technical.dbf.restore import DEFINITION as TECHNICAL_RESTORE_DBF
from stratbox.actions.operations.records.interpretation.open import DEFINITION as RECORDS_OPEN
from stratbox.actions.operations.universe.integration.commit import DEFINITION as UNIVERSE_INTEGRATE
from stratbox.actions.operations.universe.selection.slice import DEFINITION as UNIVERSE_SLICE
from stratbox.actions.operations.universe.derivation.commit import DEFINITION as UNIVERSE_DERIVE
from stratbox.actions.operations.calculations.comparison.prepare import DEFINITION as COMPARISON_PREPARE
from stratbox.actions.operations.delivery.files import DEFINITION as DELIVERY_FILES
from stratbox.actions.operations.delivery.zip import DEFINITION as DELIVERY_ZIP

from stratbox.actions.operations.external.inventory import DEFINITION as INVENTORY_INSPECT
from stratbox.actions.operations.external.processing import DEFINITION as PROCESSING_ASSESS
from stratbox.actions.operations.originals.material.open import DEFINITION as ORIGINALS_OPEN
from stratbox.actions.operations.originals.material.retain import DEFINITION as ORIGINALS_RETAIN

from stratbox.actions.operations.records.interpretation.encode import DEFINITION as RECORDS_ENCODE
from stratbox.actions.operations.records.interpretation.retain import DEFINITION as RECORDS_RETAIN

from stratbox.actions.operations.wiki.product.render import DEFINITION as RENDER_PRODUCT

from stratbox.actions.operations.records.harmonisation.standardise import DEFINITION as STANDARDISE

from stratbox.actions.operations.technical.dbf.convert import DEFINITION as DBF_CONVERT

from stratbox.actions.operations.readables.generate import DEFINITION as TRANSCRIBE
from stratbox.actions.operations.readables.verify import DEFINITION as OPEN_TRANSCRIPTION
from stratbox.actions.operations.readables.retain import DEFINITION as SAVE_TRANSCRIPTION

from stratbox.actions.operations.wiki.marts.macro import DEFINITION as _MART_0
from stratbox.actions.operations.wiki.marts.regional import DEFINITION as _MART_1

from stratbox.actions.operations.external.publication.watch import DEFINITION as PUBLICATION_0
from stratbox.actions.operations.external.publication.collect import DEFINITION as PUBLICATION_1
from stratbox.actions.operations.external.publication.render_readable import DEFINITION as PUBLICATION_2

DEFINITIONS = (PUBLICATION_0, PUBLICATION_1, PUBLICATION_2, _MART_0, _MART_1,
    TRANSCRIBE,
    OPEN_TRANSCRIPTION,
    SAVE_TRANSCRIPTION,
    DBF_CONVERT,
    STANDARDISE,
    RENDER_PRODUCT,
    RECORDS_ENCODE,
    RECORDS_RETAIN,
    INVENTORY_INSPECT,
    PROCESSING_ASSESS,
    ORIGINALS_OPEN,
    ORIGINALS_RETAIN,
    TECHNICAL_RESTORE_DBF,
    RECORDS_OPEN,
    UNIVERSE_INTEGRATE,
    UNIVERSE_SLICE,
    UNIVERSE_DERIVE,
    COMPARISON_PREPARE,
    DELIVERY_FILES,
    DELIVERY_ZIP,
    POPULATION_RECORDS, AGGREGATE_PERIODS, _0, _1, _2, _3, _4, _5, _6, _7, _8, _9, _10, _11, _12, _13, _14, _15, _16, _17, _18, _19, _20, _21, _22, _23, _24, _25, _26, _27, _28, _29, _30, _31, _32, _33, _34, _35,
    ADMIT_INPUTS, ASSEMBLE_MATRIX, RETAIN_BUNDLE, PREPARE_PRODUCT, REPRESENTATION_COVERAGE, MATERIALIZE_ARTIFACT)

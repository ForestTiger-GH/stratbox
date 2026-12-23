"""Explicit enumeration; individual modules own each definition."""
from stratbox.actions.scenarios.series.refresh import DEFINITION as _0
from stratbox.actions.scenarios.analysis.prepare import DEFINITION as _1
from stratbox.actions.scenarios.release.publish import DEFINITION as _2

from stratbox.actions.scenarios.product.member import DEFINITION as _3
from stratbox.actions.scenarios.archive.originals import DEFINITION as _4
from stratbox.actions.scenarios.regional_mart.build import DEFINITION as _regional_mart

from stratbox.actions.scenarios.kep2.render import DEFINITION as _kep2

from stratbox.actions.scenarios.macro_mart.build import DEFINITION as _MART_0
from stratbox.actions.scenarios.regional_mart.pilot import DEFINITION as _MART_1

DEFINITIONS = (_MART_0, _MART_1, _0, _1, _2, _3, _4, _regional_mart, _kep2)

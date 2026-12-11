"""Explicit enumeration; individual modules own each definition."""
from stratbox.actions.scenarios.series.refresh import DEFINITION as _0
from stratbox.actions.scenarios.analysis.prepare import DEFINITION as _1
from stratbox.actions.scenarios.release.publish import DEFINITION as _2

from stratbox.actions.scenarios.product.member import DEFINITION as _3
from stratbox.actions.scenarios.archive.originals import DEFINITION as _4
from stratbox.actions.scenarios.regional_mart.build import DEFINITION as _regional_mart

DEFINITIONS = (_0, _1, _2, _3, _4, _regional_mart)

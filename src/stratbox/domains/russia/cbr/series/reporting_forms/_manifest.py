"""Finite reporting forms definitions."""
from .f101 import F101
from .f102 import F102
from .f123 import F123
from .f134 import F134
from .f135 import F135
from .f802 import F802
from .f803 import F803
from .f805 import F805
from .publications import PUBLICATIONS

SERIES = (F101, F102, F123, F134, F135, F802, F803, F805,)
PUBLICATIONS_FEEDS = (PUBLICATIONS,)

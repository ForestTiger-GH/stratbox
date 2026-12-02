"""Explicit finite diagnostic vocabulary."""
from .service_network import DEFINITIONS as SERVICE_NETWORK
from .publications import DEFINITIONS as PUBLICATIONS
from .industry_calculations import DEFINITIONS as INDUSTRY_CALCULATIONS
from .statistics import DEFINITIONS as STATISTICS
from .project_finance import DEFINITIONS as PROJECT_FINANCE
from .reporting_forms import DEFINITIONS as REPORTING_FORMS
from .products import DEFINITIONS as PRODUCTS
from .sors.stages import DEFINITIONS as SORS_STAGES
from .sors.model import DEFINITIONS as SORS_MODEL
from .sors.crosswalk import DEFINITIONS as SORS_CROSSWALK
from .sors.inputs import DEFINITIONS as SORS_INPUTS
from .sors.products import DEFINITIONS as SORS_PRODUCTS
from .sors.serialization import DEFINITIONS as SORS_SERIALIZATION
from .sors.configuration import DEFINITIONS as SORS_CONFIGURATION
from .sors.linear import DEFINITIONS as SORS_LINEAR
from .sors.publication import DEFINITIONS as SORS_PUBLICATION
from .sors.strict import DEFINITIONS as SORS_STRICT

DEFINITIONS = (
    *SERVICE_NETWORK,
    *PUBLICATIONS,
    *INDUSTRY_CALCULATIONS,
    *STATISTICS,
    *PROJECT_FINANCE,
    *REPORTING_FORMS,
    *PRODUCTS,
    *SORS_STAGES,
    *SORS_MODEL,
    *SORS_CROSSWALK,
    *SORS_INPUTS,
    *SORS_PRODUCTS,
    *SORS_SERIALIZATION,
    *SORS_CONFIGURATION,
    *SORS_LINEAR,
    *SORS_PUBLICATION,
    *SORS_STRICT,
)

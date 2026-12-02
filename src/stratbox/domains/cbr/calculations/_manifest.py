"""Finite canonical calculations definitions."""
from .industry.debt_apk import DEBT_APK
from .industry.issuance_apk import ISSUANCE_APK
from .reporting_forms.form_101 import FORM_101
from .reporting_forms.form_102 import FORM_102
from .reporting_forms.form_123 import FORM_123
from .reporting_forms.form_134 import FORM_134
from .reporting_forms.form_135 import FORM_135
from .reporting_forms.form_802 import FORM_802
from .reporting_forms.form_803 import FORM_803
from .reporting_forms.form_805 import FORM_805
from .sors.definition import SORS
from .sors.crosswalk_definition import SORS_CROSSWALK

CALCULATIONS = (DEBT_APK, ISSUANCE_APK, FORM_101, FORM_102, FORM_123, FORM_134, FORM_135, FORM_802, FORM_803, FORM_805, SORS, SORS_CROSSWALK,)

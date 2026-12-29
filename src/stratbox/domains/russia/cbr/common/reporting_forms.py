"""Reviewed form settings shared by sources and financial models."""
from stratbox.domains.russia.cbr.common.contracts import FormSettings

F101_TABLE = FormSettings('cbr.reporting_forms.f101', '101')

F102_TABLE = FormSettings('cbr.reporting_forms.f102', '102', period_rule='standard_ytd')

F123_TABLE = FormSettings('cbr.reporting_forms.f123', '123')

F134_TABLE = FormSettings('cbr.reporting_forms.f134', '134', ('C3',), ('C1',),
    required_fields=(('REGN', 'N', 4), ('C1', 'C', 15), ('C3', 'N', 16)), require_measurement=True)

F135_TABLE = FormSettings('cbr.reporting_forms.f135', '135')

F802_TABLE = FormSettings('cbr.reporting_forms.f802', '802')

F803_TABLE = FormSettings('cbr.reporting_forms.f803', '803', ('KORR_P', 'KORR_M', 'VSEGO'), ('RAZDEL', 'STR'), 'REGN_GKO', 'flow',
    required_fields=(('REGN_GKO', 'N', 4), ('RAZDEL', 'C', 3), ('STR', 'C', 5),
        ('KORR_P', 'N', 16), ('KORR_M', 'N', 16), ('VSEGO', 'N', 16)), require_measurement=True)

F805_TABLE = FormSettings('cbr.reporting_forms.f805', '805')

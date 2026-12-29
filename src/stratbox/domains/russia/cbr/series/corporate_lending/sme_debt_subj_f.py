"""cbr.corporate_lending.sme_debt_subj_f source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, CorporateMeaning
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

SME_DEBT_SUBJ_F_PUBLICATION = Publication(
    'cbr.corporate_lending.sme_debt_subj_f', FAMILY_ID, 'SME debt by region',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/BankSector/Loans_to_corporations/01_13_F_Debt_sme_subj.xlsx', None,
)

SME_DEBT_SUBJ_F_TABLE = StatisticalSettings(
    SME_DEBT_SUBJ_F_PUBLICATION.series_id, (
        TableVariant('table_1', 'МСП\\ итого', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
        TableVariant('table_2', 'МСП\\ в\\ т\\.ч\\.\\ просроч\\.\\ итого', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
        TableVariant('table_3', 'МСП\\ в\\ рублях', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
        TableVariant('table_4', 'МСП\\ в\\ т\\.ч\\.\\ проср\\.\\ в\\ рублях', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
        TableVariant('table_5', 'МСП\\ в\\ инвалюте', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
        TableVariant('table_6', 'МСП\\ в\\ т\\.ч\\.\\ просроч\\.\\ в\\ инвалюте', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
    ), corporate=CorporateMeaning('01_13_F', 'history', 'geography', 'stock', 'SME'),
)

SME_DEBT_SUBJ_F = author_source(SeriesSpec(
    id=SME_DEBT_SUBJ_F_PUBLICATION.series_id,
    publication=SME_DEBT_SUBJ_F_PUBLICATION,
    semantics=Semantics('credit_debt_stock', ('report_date', 'territory', 'activity', 'currency', 'measure'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        SME_DEBT_SUBJ_F_PUBLICATION, SME_DEBT_SUBJ_F_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings', 'corporate_period', 'corporate_model_period'),
    ),
), SourceProfile(
    measurement='credit_debt_stock',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('table_1', 'table_2', 'table_3', 'table_4', 'table_5', 'table_6'),
    references=('geography', 'okved2'),
    status='partial_scope',
    expected_scope='observed_only',
 ))

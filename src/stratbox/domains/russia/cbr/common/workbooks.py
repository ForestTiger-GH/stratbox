"""The publisher locator, role template and public stem have independent identities."""
from dataclasses import dataclass
from types import MappingProxyType


def _triple(measure):
    return tuple(measure + '.' + axis for axis in ('total', 'rub', 'source_fx'))


def _group(*measures):
    return tuple(role for group in zip(*map(_triple, measures)) for role in group)


ROLES = MappingProxyType({
    'D6': _group('debt', 'overdue'),
    'I3': _triple('issued'),
    'Q3': _triple('issued_count'),
    'MR12': _group('debt', 'overdue', 'acquired', 'including_rights'),
    'B3': _triple('balance'), 'B1': ('balance.rub',),
    'M3': _triple('measures'), 'P1': ('measures',),
    'district': ('district.debt.total', 'district.overdue.total', 'district.issued.total'),
})


@dataclass(frozen=True)
class Book:
    code: str
    series: str
    stem: str
    layout: str
    pattern: str

    @property
    def roles(self):
        return ROLES[self.pattern]

    @property
    def rolling(self):
        return self.layout not in ('X', 'F')

    def variant_role(self, settings, variant):
        if self.layout in ('F', 'X') or settings.series_id != self.series:
            raise ValueError('cbr.sheet.explicit_heading_required')
        if len(settings.variants) != len(self.roles):
            raise ValueError('cbr.sheet.declaration_mismatch')
        return dict(zip((item.variant_id for item in settings.variants), self.roles, strict=True))[variant.variant_id]


_DECLARED = (
    Book('C01', 'cbr.corporate_lending.corp_debt_subj', '01-05-d-corp-regions', 'R', 'D6'),
    Book('C02', 'cbr.corporate_lending.corp_new_loans_subj', '01-04-d-corp-regions', 'R', 'I3'),
    Book('C03', 'cbr.corporate_lending.sme_debt_subj_f', '01-13-f-sme-regions', 'R', 'D6'),
    Book('C04', 'cbr.corporate_lending.sme_new_loans_subj_f', '01-12-f-sme-regions', 'R', 'I3'),
    Book('C05', 'cbr.corporate_lending.sme_debt_subj_i', '01-13-i-sme-ie-regions', 'R', 'D6'),
    Book('C06', 'cbr.corporate_lending.sme_new_loans_subj_i', '01-12-i-sme-ie-regions', 'R', 'I3'),
    Book('C07', 'cbr.corporate_lending.debt_0105a', '01-05-a-corp-industries', 'X', 'D6'),
    Book('C08', 'cbr.corporate_lending.issuance_0104a', '01-04-a-corp-industries', 'X', 'I3'),
    Book('C09', 'cbr.corporate_lending.corp_debt_a', '01-02-a-corp-sectors', 'A', 'D6'),
    Book('C10', 'cbr.corporate_lending.corp_new_loans_a', '01-01-a-corp-sectors', 'A', 'I3'),
    Book('C11', 'cbr.corporate_lending.corp_debt_c', '01-02-c-corp-okved2', 'A', 'D6'),
    Book('C12', 'cbr.corporate_lending.corp_new_loans_c', '01-01-c-corp-okved2', 'A', 'I3'),
    Book('C13', 'cbr.corporate_lending.sme_debt', '01-11-sme-portfolios', 'A', 'D6'),
    Book('C14', 'cbr.corporate_lending.sme_debt_activity', '01-11-f-sme-okved2', 'A', 'D6'),
    Book('C15', 'cbr.corporate_lending.sme_ie_debt_activity', '01-11-i-sme-ie-okved2', 'A', 'D6'),
    Book('C16', 'cbr.corporate_lending.sme_by_activity', '01-10-f-sme-okved2', 'A', 'I3'),
    Book('C17', 'cbr.corporate_lending.fd_okved2', '01-03-c-corp-districts', 'F', 'district'),
    Book('C18', 'cbr.corporate_lending.sme_fd_okved2', '01-12-a-sme-districts', 'F', 'district'),
    Book('C19', 'cbr.corporate_lending.sme_borrowers_info', '02-02-sme-borrowers', 'M', 'P1'),
    Book('C20', 'cbr.corporate_lending.structure_by_benchmark_interest_rate_type', '02-03-corp-benchmarks', 'M', 'P1'),
    Book('H01', 'cbr.household_lending.mortgage_debt_ind', '02-05-households', 'R', 'D6'),
    Book('H02', 'cbr.household_lending.new_loans_ind', '02-04-households', 'R', 'I3'),
    Book('H03', 'cbr.household_lending.mortgage_debt', '02-14-mortgages', 'R', 'MR12'),
    Book('H04', 'cbr.household_lending.mortgage_scpa_debt', '02-18-mortgages-scpa', 'R', 'MR12'),
    Book('H05', 'cbr.household_lending.mortgage_new_loans', '02-11-mortgages', 'R', 'I3'),
    Book('H06', 'cbr.household_lending.mortgage_scpa_new_loans', '02-16-mortgages-scpa', 'R', 'I3'),
    Book('H07', 'cbr.household_lending.mortgage_quantity', '02-10-mortgages', 'R', 'Q3'),
    Book('H08', 'cbr.household_lending.mortgage_scpa_quantity', '02-15-mortgages-scpa', 'R', 'Q3'),
    Book('H09', 'cbr.household_lending.mortgage_full', '02-02-mortgages', 'M', 'M3'),
    Book('H10', 'cbr.household_lending.mortgage_scpa_full', '02-03-mortgages-scpa', 'M', 'M3'),
    Book('H11', 'cbr.household_lending.mortgage_ihc', '02-41-mortgages-ihc', 'M', 'M3'),
    Book('F01', 'cbr.funding.funds_clients', '02-02-clients', 'R', 'B3'),
    Book('F02', 'cbr.funding.funds_org', '02-04-org-accounts', 'R', 'B3'),
    Book('F03', 'cbr.funding.dep_corp', '02-05-corp-deposits', 'R', 'B3'),
    Book('F04', 'cbr.funding.dep_entrepreneur', '02-07-ie-funds', 'R', 'B3'),
    Book('F05', 'cbr.funding.dep_ind', '02-06-households-incl-escrow', 'R', 'B3'),
    Book('F06', 'cbr.funding.dep_ind_no_escrow', '02-27-households-excl-escrow', 'R', 'B3'),
    Book('F07', 'cbr.funding.escrow_accounts', '02-28-household-escrow', 'R', 'B1'),
    Book('F08', 'cbr.funding.funds_all', '02-01-client-components', 'A', 'B3'),
    Book('F09', 'cbr.funding.budget_all', '02-29-budgets', 'M', 'B3'),
)
BOOKS = MappingProxyType({book.series: book for book in _DECLARED})
if len(BOOKS) != len(_DECLARED) or len({b.stem for b in _DECLARED}) != len(BOOKS):
    raise ValueError('cbr.sheet.duplicate_series')


def names(series):
    """Report scoped table identifiers. District roles require a qualified heading."""
    return BOOKS[series].roles

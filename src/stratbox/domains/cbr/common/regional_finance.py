"""Published measurement evidence for the rolling territorial CBR tables."""
import re

ISSUANCE = frozenset({
    'cbr.corporate_lending.corp_new_loans_subj',
    'cbr.corporate_lending.sme_new_loans_subj_f',
    'cbr.corporate_lending.sme_new_loans_subj_i',
    'cbr.household_lending.new_loans_ind',
})
FUNDING = frozenset('cbr.funding.' + code for code in (
    'funds_clients', 'funds_org', 'dep_corp', 'dep_ind', 'dep_entrepreneur',
    'dep_ind_no_escrow', 'escrow_accounts',
))
YEAR_START = re.compile(r'\bс\s+начала\s+(?:(?:текущего|отчетного|календарного)\s+)?года\b|\bytd\b', re.I)


def territory_note(value):
    return isinstance(value, str) and value.strip().casefold().startswith(('начиная с ', '*', 'примечани'))

"""Publication facts are independent of file decoding and storage."""
from dataclasses import dataclass
from datetime import date
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.publications import PublicationListing
from stratbox.domains.fns.common.access import SME_INDEX, SME_DATA, LEGAL_INDEX


@dataclass(frozen=True)
class PublicationRules:
    __semantic_type_id__ = 'domain.fns.common.publications.publication_rules'
    source_id: str
    index_url: str
    data_url: str | None
    method: str
    earliest: date
    first_day: bool = False
    max_bytes: int = 30_000_000
    archive_mode: str = "single"

    # A two-level catalog has a finite fan-out, never open-ended crawling.
    discovery_page_limit: int = 0

    def accepts(self, day):
        if not self.earliest <= day <= date(2099, 12, 31):
            return False
        if self.first_day:
            return day.day == 1
        return day == self.earliest or (day >= date(2016, 9, 10) and day.day == 10)

    @property
    def descriptor(self):
        from stratbox.actions.model.domains import PublicationDescriptor
        structured = self.method == "POST"
        return PublicationDescriptor(self.source_id, "fns", self.source_id, "dated",
            "api" if structured else "index", "structured_data" if structured else "publication",
            frozenset({"json"}) if structured else frozenset({"xls", "xlsx", "zip", "rar"}),
            ("fns.statistics",))


SME_PUBLICATION = PublicationRules("fns.sme", SME_INDEX, SME_DATA, "POST",
                                   date(2016, 8, 1), max_bytes=4_000_000)
LEGAL_PUBLICATION = PublicationRules("fns.1yur", LEGAL_INDEX, None, "GET",
                                     date(2012, 1, 1), first_day=True, archive_mode="workbook_collection",
                                     discovery_page_limit=20)


@dataclass(frozen=True)
class CardListing(PublicationListing):
    """Pure scan output. Only a remote operation may retrieve the reviewed cards."""
    __semantic_type_id__ = 'domain.fns.common.publications.card_listing'
    next_pages: tuple[RequestSpec, ...] = ()


# Reviewed historical bindings for the two reference cards (study E01/E02).
LEGAL_CARDS = ((2025, LEGAL_INDEX + "15764462/"), (2026, LEGAL_INDEX + "16601803/"))

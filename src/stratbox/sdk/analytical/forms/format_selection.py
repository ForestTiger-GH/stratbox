"""Choose a carrier only after checking whether retained evidence satisfies the work."""
from dataclasses import dataclass

from stratbox.core.formats.archives.members import ArchiveError, RarArchiveReader
from stratbox.core.runtime import ProviderBinding


@dataclass(frozen=True, slots=True)
class FormFormats:
    requested: tuple[str, ...]
    support: str

    @property
    def ranked(self):
        # Keep RAR in the listing so an unusable publication remains observable.
        if self.support == 'auto' or 'rar' not in self.requested:
            return self.requested
        return tuple(fmt for fmt in self.requested if fmt != 'rar') + ('rar',)

    def choices(self, *, fixed=None):
        """A listed, retained or manually delivered representation is exact."""
        if fixed is not None and fixed not in self.requested:
            raise ValueError('The selected format is outside the request.')
        candidates = (fixed,) if fixed is not None else self.ranked
        allowed = tuple(fmt for fmt in candidates if fmt != 'rar' or self.support != 'unavailable')
        if not allowed:
            raise ArchiveError('archive.rar_provider_missing')
        return allowed

    def summary(self):
        return {'requested': self.requested, 'ranked': self.ranked, 'rar_support': self.support}


def form_formats(space, formats):
    providers = space.providers if space is not None else {}
    support = 'auto'
    if 'rar' in formats and 'archive_reader' in providers:
        reader = providers['archive_reader']
        if isinstance(reader, ProviderBinding):
            reader = reader.provider
        if reader is None:
            support = 'unavailable'
        elif isinstance(reader, RarArchiveReader):
            support = reader.support
    return FormFormats(tuple(formats), support)


def reader_gap(codes):
    causes = set(codes) - {'execution.dependency_failed', 'acceptance.required_obligation_failed'}
    return bool(causes) and causes <= {'archive.rar_provider_missing', 'archive.rar_extractor_unavailable'}

"""One publisher feed of monthly releases without statistical table series."""
from stratbox.actions.model.domains import CommandSpec, DomainSpec, PublicationSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.lifecycle import SourceProfile, assemble_domain, author_source
from stratbox.domains.russia.moex.common.publications import ARTICLE_PATTERN, FEED, INDEX_URL, PAGE_PATTERN
from stratbox.domains.russia.moex.errors._manifest import DEFINITIONS
from stratbox.domains.russia.moex.routes import COLLECTIONS
from stratbox.shared.errors import ErrorRef


def _method(name, *errors):
    return CommandSpec(MethodRef('stratbox.domains.russia.moex.methods.publications:' + name),
        {'source_id': FEED, 'index_url': INDEX_URL, 'timezone': 'Europe/Moscow'},
        direct_errors=tuple(ErrorRef(code) for code in errors))


_RELEASES = author_source(PublicationSpec(
    FEED, title='Moscow Exchange monthly trading results',
    landing_url=INDEX_URL, index_url=INDEX_URL, page_pattern=PAGE_PATTERN,
    article_pattern=ARTICLE_PATTERN, purpose='readable_release',
    formats=frozenset({'html'}), issue_model='publisher', publisher_id='moex',
    artifact_category='page', delivery_mode='index', frequency='monthly',
    commands={
        'command.request.prepare': _method('prepare_request', 'moex.request.invalid'),
        'command.publication.scan': _method('scan', 'moex.index.invalid',
            'moex.index.conflict', 'moex.index.pagination'),
        'command.source.assess': _method('assess', 'moex.index.invalid'),
        'command.issue.select': _method('select', 'moex.index.invalid'),
        'command.publication.render_readable': _method('render_readable'),
    }), SourceProfile('exchange_wide_monthly_release',
        'Russian-language monthly summaries across exchange markets, by news ID.',
        ('The news index is paged. Each page proves only its observed window.',
         'Only verified Markdown can enter the readable collection.'), status='observed_only'))

DOMAIN = assemble_domain(DomainSpec('moex', {'publications': {FEED: _RELEASES}}, {},
    collections=COLLECTIONS, errors=DEFINITIONS))

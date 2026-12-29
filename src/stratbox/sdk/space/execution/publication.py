"""Publish admitted source and product results via the space store."""
from __future__ import annotations
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import re
from stratbox.shared.data.space.layout import SOURCE_ROLES, coordinate, relative_path
from stratbox.shared.data.space.publication import mode
from stratbox.sdk.space.intake.recognition import issue_key, partition
from stratbox.sdk.space.layout.naming import ProductAliases, readable_names, record_names
from stratbox.sdk._requests import request_digest


def _release_member(feed, route, issue, members, info, basis, parent, role):
    """Check the receipt of one rendered release before asking the store for a slot."""
    if (role != 'readables' or parent is not None or not members or len(members) != 1
            or route.entry_role != 'readables' or not re.fullmatch(feed.article_pattern, '/' + issue)):
        raise ValueError('A release requires one readable document with its publisher ID.')
    name, data = next(iter(members.items()))
    fmt = info.get('format')
    if (fmt not in {'md', 'html'} or not isinstance(data, bytes) or not data
            or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}_' + re.escape(issue + '.' + fmt), name)):
        raise ValueError('Invalid readable release member.')
    datetime.strptime(name[:10], '%Y-%m-%d')
    digest = sha256(data).hexdigest()
    if (basis != digest or info.get('member_sha256') != {name: digest}
            or not re.fullmatch('[a-f0-9]{64}', str(info.get('source_sha256', '')))
            or fmt == 'html' and info['source_sha256'] != digest):
        raise ValueError('Invalid readable release receipt.')


class PublicationAccess:
    def capture(self, target, issue, payload=None, *, asset_id=None, filename=None,
                metadata=None, role='originals', members=None, parent=None, basis=None):
        """Publish one verified representation. The receipt is returned before downstream work."""
        self._check()
        route = self.routes.resolve(target, asset_id)
        if role not in SOURCE_ROLES or (members is None) == (payload is None):
            raise ValueError('Specify one source representation or one complete member mapping.')
        day = issue_key(issue) or ''
        info = dict(metadata or {})
        if route.entry_role == 'readables':
            feed = self._catalog.domains.get(route.publication_id)
            if getattr(feed, 'purpose', None) == 'readable_release':
                _release_member(feed, route, day, members, info, basis, parent, role)
        if (role == 'records' and target == 'cbr.service_network.bank_offices'
                and info.get('schema') == 'regional-archive.v1' and info.get('date_basis') == 'archive'):
            # A supplied archive date is not a UTC capture instant.
            from dataclasses import replace
            route = replace(route, partition='day')
        key = '/'.join((route.prefix, partition(route, day), route.slot))
        for field in ('original_names', 'record_names', 'readable_names', 'naming_method'):
            info.pop(field, None)
        info.pop('publication_mode', None)
        if role in ('originals', 'readables'):
            info['publication_mode'] = mode(self.routes, route)
        if role == 'technical' and 'dbf-to-csv' not in dict(route.purposes):
            raise ValueError('space.technical_profile_required')
        if role == 'readables' and info.get('schema') == 'dbf-csv.v1':
            raise ValueError('space.dbf_is_technical')
        if role != 'originals':
            info.pop('member_filenames', None)
        if role == 'records':
            from stratbox.shared.data.space.source_profiles import source_profile
            primary_table = source_profile(route).table
        if parent is not None:
            if parent.prefix != key or parent.metadata.get('issue') != day:
                raise ValueError('Parent refers to a different source revision.')
            self.store.path(parent)
            info.setdefault('source_sha256', parent.metadata.get('source_sha256', parent.sha256))
        if filename is not None:
            relative_path(filename)
            if '/' in filename:
                raise ValueError('Only a filename may be supplied as publication metadata.')
        if payload is not None:
            filename = filename or (payload.name if isinstance(payload, Path) else None)
            ext = Path(filename or '').suffix[1:].lower() or info.get('format', '')
            if not ext and len(route.formats) == 1:
                ext = route.formats[0]
            if not re.fullmatch('[a-z0-9]{1,12}', ext):
                raise ValueError('A carrier extension is required.')
            if role == 'originals':
                if route.asset_id in ('population_workbook', 'population_operational') and filename:
                    from stratbox.domains.russia.rosstat.common.population.editions import candidate
                    declared = candidate(filename)
                    if declared and declared != (route.publication_id.removesuffix('.publications'), day):
                        raise ValueError('intake.issue_conflict')
                if ext == 'htm' and 'html' in route.formats:
                    ext = 'html'
                if route.formats and ext not in route.formats:
                    raise ValueError(f'Unsupported carrier for {target}: {ext}')
                member = 'source.' + ext
            elif role == 'records':
                member = coordinate(info.get('table', primary_table)) + '/part-0001.' + ext
            else:
                member = 'publication.' + ext
            members = {member: payload}
            if isinstance(payload, bytes) and role == 'originals':
                info.setdefault('source_sha256', sha256(payload).hexdigest())
        if filename:
            info['filename'] = filename
        display = None
        if role == 'originals':
            # Store a leaf name separately from the immutable revision key.
            names = {}
            for member in members:
                if member.startswith('source.') and '/' not in member:
                    leaf = info.get('filename') or (route.slot + Path(member).suffix)
                    if '/' in relative_path(leaf) or leaf.startswith('.'):
                        raise ValueError('Expected a portable publisher filename.')
                    leaf, method = self._naming.carrier(route, day, leaf)
                    if method != 'original':
                        info['naming_method'] = method
                else:
                    leaf = info.get('member_filenames', {}).get(member, Path(member).name)
                if '/' in relative_path(leaf) or leaf.startswith('.'):
                    raise ValueError('Expected a portable publisher filename.')
                names[member] = leaf
            if self.extracted_naming == 'dated':
                extracted = [key for key in members if key.startswith('members/') and key.lower().endswith('.dbf')]
                names.update(readable_names(route, day, extracted, extracted=info.get('member_filenames', {})))
            info['original_names'] = names
        elif role in ('readables', 'technical'):
            display = readable_names(route, day, members, technical=role == 'technical')
        elif role == 'records':
            if info.get('writer') == 'compact_matrix':
                from stratbox.actions.preparation.selection import service
                owner = service(self._catalog, target)
                if (getattr(owner, 'COMPACT', None) != 'matrix' or len(members) != 1
                        or filename != owner.filename(target, day)):
                    raise ValueError('records.invalid_matrix')
                info['record_names'] = {next(iter(members)): filename}
            else:
                info['record_names'] = record_names(self.routes, route, day, members, primary_table)
        info.update(target=target, publication_id=route.publication_id, asset_id=route.asset_id,
                    issue=day, issue_id=day, slot=route.slot)
        info.setdefault('received_at', datetime.now(timezone.utc).isoformat())
        stable = {k: v for k, v in info.items() if k not in {
            'received_at', 'filename', 'channel', 'run_id', 'source_path', 'member_sha256'}}
        identity = request_digest([key, role, day, basis, parent.key if parent else None, stable])
        return self.store.publish(role, key, members, metadata=info, basis=identity, parent=parent, display=display)

    def publish_product(self, target, scope, members, *, parents=(), metadata=None):
        self._check()
        slug = self.routes.products[target]
        label = coordinate(scope).removesuffix('-partial')
        if ('/' in label or label in {'incoming', 'rolling', 'partial', 'issues', 'deliveries'}
                or re.fullmatch(r'[reb][0-9]{6,}', label)):
            raise ValueError('Expected one non-reserved product scope token.')
        info = dict(metadata or {})
        limited = info.get('status') == 'partial' or info.get('coverage') in ('partial', 'unknown')
        if limited and not scope.endswith('-partial'):
            scope += '-partial'
        info.update(target=target, scope=scope)
        from stratbox.actions.products.regional_mart.contracts import PERIOD_PROFILES
        if slug == 'regional-mart' and scope.removesuffix('-partial') in PERIOD_PROFILES:
            from stratbox.actions.products.regional_mart.periods.publication import identities
            info['member_sha256'] = identities(members, scope, info)
        if parents:
            info['inputs'] = self.store.snapshot(tuple(parents), metadata={'target': target, 'scope': scope})
        with self._gate:
            aliases = ProductAliases(self.store.list('wiki', slug))
            display = aliases.names(slug, scope, members, issue=info.get('issue'))
            return self.store.publish('wiki', slug + '/' + scope, members, metadata=info,
                                      basis=request_digest(info), display=display)

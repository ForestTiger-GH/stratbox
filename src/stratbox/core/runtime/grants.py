"""Bind provider operation arguments to an admitted effect's exact intent."""
from collections.abc import Mapping
from pathlib import PurePath

from stratbox.core.materials.references import provider_scope
from stratbox.core.network.contracts import HttpRequest
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.materials.effects import NamedEffectIntent
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.identity import ByteIdentity


def argument(args, kwargs, index, name, default=None):
    return args[index] if len(args) > index else kwargs.get(name, default)


def read_request(args, kwargs):
    request = argument(args, kwargs, 0, 'request')
    allowed = (isinstance(request, RequestSpec) and
        (request.method in {'GET', 'HEAD'} or request.method == 'POST' and request.read_only is True))
    allowed |= (isinstance(request, HttpRequest) and
        (request.method == 'GET' or request.method == 'POST' and request.read_only_post is True))
    if not allowed:
        raise ExecutionFailure('http.read_only_request_required')


def _path(value):
    return str(PurePath(value)) if isinstance(value, (str, PurePath)) and str(value) else None


def _same(left, right):
    return _path(left) is not None and _path(left) == _path(right)


def _file(grant, method, args, kwargs, provider, guarded):
    intent = grant.intent
    if not isinstance(intent, (ImmutableMaterialRef, NamedEffectIntent)):
        return False
    destination = intent.location if isinstance(intent, ImmutableMaterialRef) else intent.destination
    if intent.provider_scope != provider_scope(provider, destination):
        return False
    source = getattr(intent, 'source', None)
    if source is not None and getattr(intent, 'source_provider_scope', None) is not None:
        if intent.source_provider_scope != provider_scope(provider, source):
            return False
    expected_resource = source if isinstance(intent, NamedEffectIntent) and intent.operation in {'move', 'delete'} else destination
    if not _same(grant.resource, expected_resource):
        return False
    first = argument(args, kwargs, 0, 'path')
    if grant.reconciliation:
        from stratbox.core.storage.filestore import LocalFileStore
        return (method == 'stage_content' and grant.kind == 'storage.write'
            and isinstance(provider, LocalFileStore) and isinstance(intent, ImmutableMaterialRef)
            and intent.guarantee == 'immutable_content' and intent.effect_id == grant.effect_id
            and isinstance(intent.identity, ByteIdentity) and PurePath(destination).name == intent.identity.sha256
            and _same(first, PurePath(destination).parent))
    if method == 'stage_content':
        return isinstance(intent, ImmutableMaterialRef) and _same(first, PurePath(destination).parent)
    if method == 'stage_write':
        return _same(first, destination) and (isinstance(intent, ImmutableMaterialRef) or intent.operation == 'copy')
    if method == 'guard_directory':
        return any(_same(first, PurePath(path).parent) for path in (source, destination) if path)
    if method == 'makedirs':
        return _same(first, PurePath(destination).parent)
    if method in {'create_if_absent', 'create_immutable'}:
        data = argument(args, kwargs, 1, 'data')
        return (_same(first, destination) and isinstance(data, bytes)
            and ByteIdentity.of(data) == intent.identity
            and (isinstance(intent, ImmutableMaterialRef) or intent.operation == 'copy' and intent.policy == 'create_only'))
    if method == 'replace_if_revision':
        data = argument(args, kwargs, 1, 'data')
        revision = argument(args, kwargs, 2, 'expected_revision')
        return (isinstance(intent, NamedEffectIntent) and intent.operation == 'copy'
            and intent.policy == 'replace_if_matches' and _same(first, destination)
            and isinstance(data, bytes) and ByteIdentity.of(data) == intent.identity
            and revision is not None and revision == intent.expected_destination_revision)
    if method in {'apply_named_mutation', 'record_named_transition'}:
        submitted = argument(args, kwargs, 1, 'intent')
        return (first == grant.effect_id and isinstance(intent, NamedEffectIntent)
            and fingerprint(submitted) == fingerprint(intent))
    if method in {'remove_expected', 'rename_expected'}:
        operation = 'delete' if method == 'remove_expected' else 'move'
        return (isinstance(intent, NamedEffectIntent) and intent.operation == operation
            and _same(getattr(first, 'path', None), source)
            and getattr(first, 'identity', None) == intent.expected_source
            and intent.expected_source_revision is not None
            and getattr(first, 'revision', None) == intent.expected_source_revision
            and guarded(grant, PurePath(source).parent)
            and (operation == 'delete' or _same(argument(args, kwargs, 1, 'destination'), destination)))
    return False


def permits(grant, role, method, args, kwargs, provider, selection=None, *, guarded=lambda grant, path: False):
    """Check exact public operation arguments before the provider is invoked."""
    if role == 'record_store':
        intent = grant.intent
        if (grant.kind != 'records.commit' or not isinstance(intent, Mapping) or kwargs
                or method != ('reconcile' if grant.reconciliation else 'commit')
                or len(args) != (1 if grant.reconciliation else 2)
                or intent.get('request') != args[0] or intent.get('provider_scope') != grant.resource
                or intent.get('operation') != grant.kind
                or fingerprint(provider.describe(args[0])) != fingerprint(intent['slot'])
                or grant.effect_id != fingerprint((grant.kind, intent))):
            return False
        return grant.reconciliation or (isinstance(args[1], Mapping)
            and fingerprint(args[1]) == intent['payload'])
    if role == 'universe':
        intent = grant.intent
        return (method == ('reconcile' if grant.reconciliation else 'commit')
                and len(args) == 1 and not kwargs and isinstance(intent, Mapping)
                and intent.get('request') == args[0] and intent.get('operation') == grant.kind
                and grant.kind in {'universe.integrate', 'universe.derive'}
                and intent.get('provider_scope') == grant.resource
                and fingerprint(provider.describe(args[0])) == fingerprint(intent)
                and grant.effect_id == fingerprint((grant.kind, intent)))
    if role == 'filestore':
        return _file(grant, method, args, kwargs, provider, guarded)
    if role == 'lifecycle':
        if method == 'record_publication':
            update = argument(args, kwargs, 0, 'update')
            return (grant.kind == 'publication.record' and isinstance(update, Mapping)
                    and grant.resource == update.get('feed')
                    and grant.intent == {'scope': provider.storage_scope(), 'digest': fingerprint(update)}
                    and grant.effect_id == 'publication:' + fingerprint(grant.intent))
        from stratbox.shared.data.lifecycle import ChangeObservation
        change = argument(args, kwargs, 0, 'change')
        return (method == 'observe_change' and grant.kind == 'lifecycle.change'
            and isinstance(change, ChangeObservation) and grant.resource == change.change_id
            and isinstance(grant.intent, Mapping)
            and grant.intent.get('change_identity') == fingerprint(change)
            and grant.intent.get('provider_scope') == provider.storage_scope())
    if role == 'products':
        from stratbox.shared.data.product_lifecycle import DeliveryIntent, ProductPublicationIntent, ProductDeliveryReceipt
        submitted = argument(args, kwargs, 0, 'intent')
        if method == 'commit_product_transition':
            from stratbox.core.runtime.products import publication_binding
            return (grant.kind == 'product.publication'
                and isinstance(submitted, ProductPublicationIntent)
                and isinstance(grant.intent, Mapping)
                and grant.intent == publication_binding(provider.storage_scope(), submitted)
                and grant.resource == submitted.slot.identity
                and grant.effect_id == 'product:' + fingerprint((provider.storage_scope(), submitted)))
        if method in {'register_product_delivery', 'record_product_delivery'}:
            from stratbox.core.runtime.products import delivery_binding
            phase = 'register' if method == 'register_product_delivery' else 'record'
            receipt = argument(args, kwargs, 1, 'receipt') if phase == 'record' else None
            if phase == 'record' and not isinstance(receipt, ProductDeliveryReceipt):
                return False
            if (grant.kind != 'product.delivery' or not isinstance(submitted, DeliveryIntent)
                    or grant.resource != submitted.delivery_id
                    or grant.intent != delivery_binding(provider.storage_scope(), submitted, phase, receipt)):
                return False
            parts = ('product.delivery.' + phase, provider.storage_scope(), submitted.identity)
            if phase == 'record':
                parts = (*parts, receipt.identity)
            return grant.effect_id == fingerprint(parts)
        return False
    if role in {'datasets', 'dataset_writer'}:
        intent, dataset = grant.intent, argument(args, kwargs, 0, 'dataset')
        destination = argument(args, kwargs, 1, 'destination')
        scope = getattr(provider, 'storage_scope', None)
        scope = scope(str(destination)) if callable(scope) else getattr(provider, 'scope_id', None)
        return (isinstance(intent, Mapping) and _same(destination, grant.resource)
            and _same(destination, intent.get('destination')) and scope == intent.get('provider_scope')
            and getattr(provider, 'provider_id', None) == intent.get('provider_id')
            and fingerprint(dataset) == intent.get('identity')
            and kwargs.get('identity') == intent.get('identity'))
    if role == 'notification':
        intent = argument(args, kwargs, 0, 'intent')
        if not isinstance(grant.intent, Mapping) or not isinstance(intent, Mapping):
            return False
        route = intent.get('route')
        scope = getattr(selection, 'scope_id', None)
        identity = getattr(selection, 'provider_id', None) or getattr(provider, 'provider_id', None)
        if scope is None:
            declared = getattr(provider, 'storage_scope', None)
            scope = declared(str(route)) if callable(declared) else getattr(provider, 'scope_id', None)
        return (isinstance(scope, str) and bool(scope) and len(scope) <= 4096
            and grant.resource == fingerprint((identity, scope, route))
            and intent.get('id') == grant.effect_id and fingerprint(intent) == fingerprint(grant.intent))
    if role == 'notification_state':
        intent = grant.intent
        if not isinstance(intent, Mapping) or intent.get('operation') != method:
            return False
        if method == 'prepare':
            subscription = kwargs.get('subscription_id', 'default')
            return (subscription == grant.resource == intent.get('subscription_id')
                and fingerprint(argument(args, kwargs, 0, 'facts')) == intent.get('source_identity')
                and fingerprint((kwargs.get('selector'), kwargs.get('route'))) == intent.get('policy_identity'))
        if method == 'acknowledge':
            subscription, identity, receipt = (argument(args, kwargs, 0, 'subscription_id'),
                argument(args, kwargs, 1, 'intent_id'), argument(args, kwargs, 2, 'receipt'))
            return (subscription == grant.resource == intent.get('subscription_id')
                and identity == intent.get('intent_id') and getattr(receipt, 'effect_id', None) == identity
                and getattr(receipt, 'status', None) == 'confirmed')
        return False
    # An additional role's declared complete operation is its provider-level
    # capability. Such mutations return detached values, never live handles.
    return grant.resource is None


def permits_commit(grant, method, args, kwargs):
    intent = grant.intent
    if method == 'stage_content':
        return isinstance(intent, ImmutableMaterialRef) and argument(args, kwargs, 0, 'identity') == intent.identity
    mode, revision = argument(args, kwargs, 0, 'mode'), argument(args, kwargs, 1, 'expected_revision')
    if isinstance(intent, ImmutableMaterialRef):
        return mode == 'immutable' and revision is None
    if isinstance(intent, NamedEffectIntent) and intent.operation == 'copy':
        if intent.policy == 'create_only':
            return mode == 'immutable' and revision is None
        return (mode == 'replace_expected_revision' and revision is not None
            and revision == intent.expected_destination_revision)
    return False

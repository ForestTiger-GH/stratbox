"""Transcribe supplied or retained sources. Only an independently accepted review may be retained."""
from stratbox.sdk.space.acquisition.sources import accepted_original, invoke, open_original
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.transcription import MEDIA, SCHEMA, request, validate_claim
from stratbox.shared.data.codecs.identity import fingerprint


def generate(space, target, issue, *, profile, reference=None, material=None,
             filename=None, format=None, asset_id=None):
    if reference is not None and (material is not None or filename is not None):
        raise ValueError('space.ambiguous_material')
    if reference is not None:
        source = open_original(space, target, issue, reference=reference, asset_id=asset_id)
    with space.box() as box:
        if reference is None:
            route = space.routes.resolve(target, asset_id, purpose='originals')
            source = accepted_original(space, box, route, issue, material, filename, format, None, decode=False)
        claim = request(source.material, profile)
        result = invoke(box, 'operation.publication.transcribe',
                        {'material': source.material, 'profile': profile}, target,
                        asset_id=claim['asset_id'])
        return dict(result, claim=claim)


def inspect(space, publication, claim, review):
    validate_claim(claim)
    route = space.routes.resolve(claim['target'], claim['asset_id'])
    if route.asset_id != claim['asset_id']:
        raise ValueError('space.transcription_mismatch')
    inputs = {'publication': publication, 'claim': claim}
    if review is not None:
        inputs['review'] = review
    with space.box() as box:
        result = invoke(box, 'operation.readables.open', inputs,
                        claim['target'], asset_id=claim['asset_id'])
    return dict(result, claim=claim)


def retain(space, publication, claim, review):
    return _publish(space, inspect(space, publication, claim, review), review)


def _publish(space, checked, review):
    """Consume only verified operation outputs. A named request verifies its input once."""
    publication, claim = checked['publication'], checked['claim']
    if checked['evidence']['review'] != 'accepted':
        raise ValueError('space.transcription_review_required')
    name = 'transcription-' + fingerprint(claim)[:20] + '.json'
    ref, = space.capture(claim['target'], claim['issue_id'], asset_id=claim['asset_id'],
                         role='readables', members={name: checked['publication'].data},
                         metadata={'schema': SCHEMA, 'source_sha256': claim['source_sha256'],
                                   'transcription': dict(claim), 'review': dict(review),
                                   'member_sha256': {name: publication.identity.sha256}},
                         basis=fingerprint((claim, review)))
    return ref


def reopen(space, reference):
    ref = space.store.inspect_member(reference)
    if ref.role != 'readables' or ref.metadata.get('schema') != SCHEMA:
        raise ValueError('space.transcription_required')
    claim = ref.metadata['transcription']
    validate_claim(claim)
    if any(claim[key] != ref.metadata[key] for key in ('target', 'asset_id', 'source_sha256', 'issue_id')):
        raise ValueError('space.transcription_mismatch')
    publication = Material(space.read(ref), MEDIA, claim['target'], 'utf-8',
                           {'asset_id': claim['asset_id'], 'issue_id': claim['issue_id']})
    checked = inspect(space, publication, claim, ref.metadata['review'])
    if checked['evidence']['review'] != 'accepted':
        raise ValueError('space.transcription_review_required')
    return checked

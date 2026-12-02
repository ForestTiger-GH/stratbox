"""Physical originals and manifest mirrors preserve their limited authority."""
from io import BytesIO
import json
from zipfile import ZipFile

from stratbox.actions.catalog import DomainCatalog
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.materials.carriers import Material
from product_lifecycle_helpers import build_product, build_originals


def test_unpublished_edition_manifest_mirror_creates_no_canonical_publication(tmp_path):
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        product = build_product(box)
        token = box.products.current(product.scope.slot)
        with box.invoke('command.release.materialize_manifest', inputs={
                'edition': product.reference, 'destination': 'review/edition.json'}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('receipt').status == 'confirmed'
        body = restore_tree(json.loads((tmp_path/'review/edition.json').read_bytes()))
        assert body['schema'] == 'stratbox.product-manifest/1'
        assert body['edition'] == product.reference and body['manifest'] == product.edition.manifest
        assert body['meaning'] == 'physical_mirror_of_exact_edition'
        assert box.products.current(product.scope.slot) == token and token.current is None
        assert not box.products.history(slot=product.scope.slot).records
        assert len(box.products.editions().records) == 1
        assert not any(fact.kind == 'product.published' for fact in box.session.journal.read())


def test_zip_originals_remain_qualified_for_preservation_after_semantic_decode_refusal(tmp_path):
    output = BytesIO()
    with ZipFile(output, 'w') as archive:
        archive.writestr('unreviewed-layout.bin', b'An intentionally unsupported scientific layout.')
    material = Material(output.getvalue(), 'application/zip')
    with StrategyBox(domains=DomainCatalog({}), providers={'filestore': LocalFileStore(tmp_path)}) as box:
        with box.invoke('command.json.decode', inputs={'material': material}) as semantic:
            assert semantic.outcome == 'failed' and not semantic.accepted_uses
        product = build_originals(box, material)
        assert product.edition.manifest.coverage.status == 'complete'
        assert product.edition.qualification.outcome == 'pass'
        assert product.profile.intended_use == 'originals'
        assert product.member.content == product.member.representation
        assert product.member.artifact.byte_identity == material.identity
        assert (tmp_path/product.member.artifact.reference.location).read_bytes() == material.data
        claims = box.evidence.qualifications(product.member.content).claims
        assert not {claim.kind for claim in claims} & {
            'valid_observations', 'scientific_derivation', 'calculation_applicability'}
        assert box.products.current(product.scope.slot).current is None
        assert not box.products.history(slot=product.scope.slot).records

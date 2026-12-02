"""Real managed editions retain the exact cross-owner recovery obligations."""
from datetime import datetime,timezone

import pytest

from stratbox.core.recovery.owner_validation import validate_products
from stratbox.core.recovery.verification import validate_recovery_package
from stratbox.sdk.profile import LocalProfile
from product_lifecycle_helpers import build_product


def _publish(box,product):
    with box.invoke('operation.release.publish',inputs={
            'edition':box.evidence.bind(product.reference),
            'expected_token':box.products.current(product.scope.slot),
            'transition_id':'publication-fixture','reason':'Publish the exact controlled fixture.',
            'evaluated_at':datetime.now(timezone.utc)}) as result:
        assert result.outcome=='succeeded',result.diagnostics
        return result.output('publication')


def test_real_product_backup_verifies_canonical_and_effect_truth(tmp_path):
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        product=build_product(profile.box)
        publication=_publish(profile.box,product)
        assert publication.current.current==product.reference
        manifest=profile.export_recovery(tmp_path/'package')
        assert manifest['format']=='stratbox.recovery.v4'
        assert validate_recovery_package(tmp_path/'package')==manifest


def test_canonical_publication_cannot_invent_missing_effect_owner_evidence(tmp_path):
    with LocalProfile(tmp_path/'profile',artifact_root=tmp_path/'files') as profile:
        product=build_product(profile.box)
        _publish(profile.box,product)
        effects=profile.providers['effect_state']
        validate_products(profile.journal,effects)
        class MissingPublication:
            def get(self,identity):
                result=effects.get(identity)
                return None if result is not None and result.kind=='product.publication' else result
            def page(self,**query):
                return effects.page(**query)
        with pytest.raises(ValueError,match='product_effect_conflict'):
            validate_products(profile.journal,MissingPublication())

"""Finite basis capacity supports 4,000 sources across distinct input roles."""
import pytest

from stratbox.shared.data.processing.basis import BasisKey, BasisUse, BasisManifest, MAX_BASIS_USES
from stratbox.shared.data.qualifications import ScopeRef


def test_finite_basis_capacity_preserves_distinct_roles_and_refuses_next_item():
    uses = tuple(BasisUse('reference', BasisKey('reference', 'reference.' + str(i)),
        'exact', 'input-' + str(i % 3), ScopeRef('source', 'source.' + str(i // 3)))
        for i in range(MAX_BASIS_USES))
    manifest = BasisManifest(uses)
    assert len(manifest.uses) == MAX_BASIS_USES == 20000
    assert len({use.identity for use in manifest.uses}) == MAX_BASIS_USES
    with pytest.raises(ValueError, match='processing.basis_manifest_invalid'):
        BasisManifest((*uses, uses[0]))

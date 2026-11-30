"""Finite failure alternatives remain typed through lookup and evidence admission."""
import pytest

from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.core.effects.evidence import admit_evidence
from stratbox.core.observability.diagnostics import normalize_exception
from stratbox.core.effects.contracts import EffectReceipt
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.errors import StratboxError, standard_error_catalog


def test_missing_target_is_a_typed_failure_with_context_and_preflight_location():
    domains=DomainCatalog({})
    with pytest.raises(StratboxError) as failure:
        domains.get('fixture.missing')
    assert failure.value.code=='catalog.target_unknown'
    assert dict(failure.value.context)=={'subject':'fixture.missing'}
    with StrategyBox(domains=domains) as box:
        report=box.preflight('command.material.inspect',target='fixture.missing',
            inputs={'material':Material(b'original')})
        assert not report.admissible
        occurrence=next(item for item in report.diagnostics if item.code=='catalog.target_unknown')
        assert occurrence.context['subject']=='fixture.missing'
        assert occurrence.location.action_id=='command.material.inspect'
        assert occurrence.location.run_id is None


@pytest.mark.parametrize('status,expected',(
    ('rejected','effect.evidence_rejected'),('unknown','effect.evidence_unknown')))
def test_negative_effect_evidence_has_one_explicit_registered_code(status,expected):
    receipt=EffectReceipt('fixture','storage.write','unknown',resource='fixture')
    admission=admit_evidence(receipt,{'status':status})
    assert admission.finding==expected
    occurrence=normalize_exception(StratboxError(admission.finding))[-1]
    assert occurrence.code==expected
    assert standard_error_catalog()[expected].code==expected
    assert 'effect.evidence_' not in standard_error_catalog()
    assert 'catalog.target_' not in standard_error_catalog()

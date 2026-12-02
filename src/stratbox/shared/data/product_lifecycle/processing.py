"""Product work coordinates for the common finite processing mechanism."""
from __future__ import annotations

from dataclasses import dataclass

from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError
from ._validation import Identity, text, values
from .composition import ProductMemberBinding
from .definitions import ProductRequirements, ProductSlotKey
from .delivery import DeliveryIntent
from .publication import ProductPublicationIntent


@dataclass(frozen=True, slots=True)
class ProductProcessingKey(Identity):
    __semantic_type_id__ = 'data.product_processing_key'
    slot: ProductSlotKey
    member_key: MemberKey | None = None
    profile_id: str | None = None

    def __post_init__(self):
        if (not isinstance(self.slot, ProductSlotKey)
                or self.member_key is not None and (not isinstance(self.member_key, MemberKey)
                    or self.member_key.scope != self.slot.identity)):
            raise StratboxValueError('processing.requirement_invalid')
        if self.profile_id is not None:
            text(self.profile_id, 'processing.requirement_invalid')


@dataclass(frozen=True, slots=True)
class ProductProcessingGoal(Identity):
    __semantic_type_id__ = 'data.product_processing_goal'
    requirements: ProductRequirements
    members: tuple[ProductMemberBinding, ...] = ()
    stages: tuple[str, ...] = ('edition',)
    edition: AcceptedUseRef | None = None
    publication: ProductPublicationIntent | None = None
    delivery: DeliveryIntent | None = None

    def __post_init__(self):
        if not isinstance(self.requirements, ProductRequirements):
            raise StratboxValueError('processing.goal_invalid')
        values(self.members, ProductMemberBinding, 'processing.goal_invalid', 100)
        stages = tuple(self.stages)
        if (not stages or len(set(stages)) != len(stages)
                or set(stages) - {'representation', 'retained', 'edition', 'publication', 'delivery'}
                or len({member.key for member in self.members}) != len(self.members)
                or any(member.key.scope != self.requirements.slot.identity for member in self.members)
                or self.edition is not None and not isinstance(self.edition, AcceptedUseRef)
                or self.publication is not None and (not isinstance(self.publication, ProductPublicationIntent)
                    or self.publication.slot != self.requirements.slot or self.publication.edition != self.edition)
                or self.delivery is not None and (not isinstance(self.delivery, DeliveryIntent)
                    or self.delivery.edition != self.edition)
                or ('publication' in stages) != (self.publication is not None)
                or ('delivery' in stages) != (self.delivery is not None)):
            raise StratboxValueError('processing.goal_invalid')
        object.__setattr__(self, 'members', tuple(sorted(self.members, key=lambda member: member.key.identity)))
        object.__setattr__(self, 'stages', stages)

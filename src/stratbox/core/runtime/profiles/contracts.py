"""Immutable local operating limits."""
from dataclasses import dataclass, field
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.state_evidence import AcceptedUseRef, ObjectRef

_DEFAULT_EFFECT_HOT_BYTES = 3200 * 1024**2


@dataclass(frozen=True, slots=True)
class MaintenancePolicy:
    """One explicit retention request across the independently owned stores."""
    disposition: str = 'archive'
    through: int | None = None
    prune_through: int | None = None
    retire_current_accepted_ids: tuple[str, ...] = ()
    protected_accepted_ids: tuple[str, ...] = ()
    retire_persistent: bool = False
    retire_accepted_uses: tuple[AcceptedUseRef, ...] = ()
    retire_groups: tuple[str, ...] = ()
    retire_observation_proofs: tuple[ObjectRef, ...] = ()
    collect_objects: bool = True

    def __post_init__(self):
        if (self.disposition not in {'archive', 'discard'}
                or type(self.retire_persistent) is not bool or type(self.collect_objects) is not bool
                or any(value is not None and (type(value) is not int or value < 0)
                       for value in (self.through, self.prune_through))):
            raise StratboxValueError('profile.maintenance_policy_invalid')
        for name in ('retire_current_accepted_ids', 'protected_accepted_ids', 'retire_groups'):
            if not isinstance(getattr(self, name), (tuple, list)):
                raise StratboxValueError('profile.maintenance_policy_invalid')
            values = tuple(getattr(self, name))
            if len(values) > 1000 or any(not isinstance(value, str) or not 0 < len(value) <= 1024 for value in values):
                raise StratboxValueError('profile.maintenance_policy_invalid')
            object.__setattr__(self, name, tuple(dict.fromkeys(values)))
        if not isinstance(self.retire_accepted_uses, (tuple, list)) or not isinstance(self.retire_observation_proofs, (tuple, list)):
            raise StratboxValueError('profile.maintenance_policy_invalid')
        refs, proofs = tuple(self.retire_accepted_uses), tuple(self.retire_observation_proofs)
        if len(refs) > 1000 or any(not isinstance(ref, AcceptedUseRef) for ref in refs) or len(set(refs)) != len(refs):
            raise StratboxValueError('profile.maintenance_policy_invalid')
        object.__setattr__(self, 'retire_accepted_uses', refs)
        if (len(proofs) > 1000 or any(not isinstance(ref, ObjectRef) or ref.kind != 'source.observation' for ref in proofs)
                or len(set(proofs)) != len(proofs)):
            raise StratboxValueError('profile.maintenance_policy_invalid')
        object.__setattr__(self, 'retire_observation_proofs', proofs)
        if (refs or proofs or self.retire_groups) and self.disposition != 'discard':
            raise StratboxValueError('profile.maintenance_policy_invalid')

@dataclass(frozen=True, slots=True)
class PersistentLimits:
    min_free_bytes: int = 64 * 1024**2
    projection_reserve_records: int = 100
    projection_reserve_bytes: int = 4 * 1024**2
    max_projection_backlog: int = 100_000
    max_owner_physical_bytes: int = 64 * 1024**3
    admission_high_watermark: float = 0.8
    admission_low_watermark: float = 0.6
    source_state: dict = field(default_factory=dict)
    effects: dict = field(default_factory=dict)
    notifications: dict = field(default_factory=dict)
    journal: dict = field(default_factory=lambda: {'settlement_reserve_records': 8})
    recovery: dict = field(default_factory=dict)

    def __post_init__(self):
        from types import MappingProxyType
        for name in ('min_free_bytes', 'projection_reserve_records', 'projection_reserve_bytes'):
            if type(getattr(self, name)) is not int or getattr(self, name) < 0:
                raise StratboxValueError('profile.reserve_invalid')
        for name in ('max_projection_backlog', 'max_owner_physical_bytes'):
            if type(getattr(self, name)) is not int or getattr(self, name) < 1:
                raise StratboxValueError('profile.capacity_invalid')
        if (type(self.admission_high_watermark) not in (int, float)
                or type(self.admission_low_watermark) not in (int, float)
                or not 0 < self.admission_low_watermark < self.admission_high_watermark <= 1):
            raise StratboxValueError('profile.watermark_invalid')
        for name in ('source_state', 'effects', 'notifications', 'journal', 'recovery'):
            values = dict(getattr(self, name))
            if name == 'effects':
                # This logical allowance covers 100 terminal reservations of 16 MiB
                # plus room for settled evidence. Profile worker overrides do not resize it.
                values.setdefault('max_hot_bytes', _DEFAULT_EFFECT_HOT_BYTES)
                values.setdefault('max_retention_basis_total_bytes', self.max_owner_physical_bytes)
            if name == 'journal':
                values.setdefault('settlement_reserve_records', 8)
                if (type(values['settlement_reserve_records']) is not int
                        or values['settlement_reserve_records'] < 8):
                    raise StratboxValueError('profile.reserve_invalid')
            object.__setattr__(self, name, MappingProxyType(values))
        # Validate the complete recovery policy when the profile is composed,
        # before any writer can be created with an unusable export budget.
        from stratbox.core.recovery.contracts import RecoveryLimits
        RecoveryLimits(**self.recovery)


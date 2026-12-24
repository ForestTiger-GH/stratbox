"""Domain-authored captions and statistical treatment of one territorial series."""
from dataclasses import dataclass, field

from stratbox.shared.time.aggregation import PeriodRule


@dataclass(frozen=True)
class Sheet:
    metric_id: str
    name: str
    title: str
    unit: str
    source: str
    targets: tuple[str, ...]
    rule: PeriodRule = PeriodRule.END
    report: str = ''
    native_unit: str = field(kw_only=True)
    native_scale: int = field(default=1, kw_only=True)
    output_scale: int = field(default=1, kw_only=True)

    def __post_init__(self):
        # The unit of the source is independent of the Russian output caption.
        allowed = {
            ('count', 1, 1): 'ед.', ('person', 1, 1): 'чел.', ('percent', 1, 1): '%',
            ('RUB', 10**6, 10**9): 'млрд руб.', ('RUB', 10**9, 10**9): 'млрд руб.',
        }
        if (type(self.native_scale) is not int or type(self.output_scale) is not int
                or allowed.get((self.native_unit, self.native_scale, self.output_scale)) != self.unit):
            raise ValueError(f'Inconsistent regional display unit for {self.metric_id}.')

    @property
    def sme(self):
        return self.metric_id.startswith(('credit.sme.', 'credit.sme_ip.', 'fns.sme.'))

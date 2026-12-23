"""Domain-authored captions and statistical treatment of one territorial series."""
from dataclasses import dataclass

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

    @property
    def sme(self):
        return self.metric_id.startswith(('credit.sme.', 'credit.sme_ip.', 'fns.sme.'))

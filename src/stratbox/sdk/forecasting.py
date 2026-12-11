"""Public forecast authoring, calculation, revision and export workspace."""
from __future__ import annotations

from dataclasses import replace
from datetime import date
from hashlib import sha256
from pathlib import Path
from typing import Literal

from stratbox.forecasting.calendar import ForecastPeriod, parse_period, subperiods
from stratbox.forecasting.editing import (CellChange, CellEdit, ForecastPatch, NumberLocale, PatchPreview,
                                          parse_number, preview_headings, preview_patch, preview_rectangle)
from stratbox.forecasting.evaluate import ForecastEvaluation, evaluate
from stratbox.forecasting.export import ForecastExport, ForecastExportOptions, save_xlsx
from stratbox.forecasting.facts import AcceptedDatasetReader, FactSelection, load_facts
from stratbox.forecasting.local_repository import SqliteForecastRepository
from stratbox.forecasting.models import (CellKey, ForecastCell, ForecastDocument, ForecastFacts, ForecastRevision,
                                         ForecastRule, ForecastRuleSet, ForecastScenario, HistoricalValue,
                                         IndicatorBinding, NoteBlock)
from stratbox.forecasting.presets import lending_forecast
from stratbox.forecasting.repository import ForecastRepository
from stratbox.forecasting.validation import ForecastFinding
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError


class ForecastWorkspace:
    def __init__(self, repository: ForecastRepository | str | Path):
        self.repository = (SqliteForecastRepository(repository) if isinstance(repository, (str, Path)) else repository)
        self._previous: ForecastEvaluation | None = None

    @staticmethod
    def load_facts(reader: AcceptedDatasetReader, reference: AcceptedUseRef, *, cutoff: date,
                   selections: tuple[FactSelection, ...], max_bytes: int = 4 * 1024**2) -> ForecastFacts:
        return load_facts(reader, reference, cutoff=cutoff, selections=selections, max_bytes=max_bytes)

    def create(self, document: ForecastDocument) -> ForecastDocument:
        return self.repository.create(document)

    def load(self, document_id: str) -> ForecastDocument:
        return self.repository.load(document_id)

    def preview_patch(self, document_id: str, patch: ForecastPatch) -> PatchPreview:
        return preview_patch(self.load(document_id), patch, previous=self._previous)

    def preview_rectangle(self, document_id: str, text: str, *, scenario_id: str,
                          indicators: tuple[str, ...], periods: tuple[ForecastPeriod, ...],
                          locale: NumberLocale) -> PatchPreview:
        return preview_rectangle(self.load(document_id), text, scenario_id=scenario_id,
                                 indicators=indicators, periods=periods, locale=locale)

    def preview_headings(self, document_id: str, text: str, *, scenario_id: str, locale: NumberLocale) -> PatchPreview:
        return preview_headings(self.load(document_id), text, scenario_id=scenario_id, locale=locale)

    def apply_patch(self, document_id: str, patch: ForecastPatch) -> ForecastDocument:
        preview = self.preview_patch(document_id, patch)
        if not preview.applicable:
            raise StratboxValueError(preview.errors[0].code)
        result = preview.evaluation
        if result is None:
            raise StratboxValueError('forecast.patch_invalid')
        stored = self.repository.save_draft(result.document, expected_version=patch.expected_version)
        self._previous = result
        return stored

    def undo(self, document_id: str, *, expected_version: int) -> ForecastDocument:
        current = self.load(document_id)
        if type(expected_version) is not int or expected_version <= 0 or current.version != expected_version:
            raise StratboxValueError('forecast.version_conflict')
        previous = self.repository.load_version(document_id, expected_version - 1)
        keys = current.entered.keys() | previous.entered.keys()
        reverse = ForecastPatch(expected_version, tuple(CellEdit(key, previous.entered.get(key))
                                                       for key in sorted(keys)), previous.note, rules=previous.rules)
        return self.apply_patch(document_id, reverse)

    def select_authority(self, document_id: str, key: CellKey, authority: Literal['compare', 'entered', 'derived'], *,
                         expected_version: int) -> ForecastDocument:
        document = self.load(document_id)
        if type(expected_version) is not int or expected_version != document.version:
            raise StratboxValueError('forecast.version_conflict')
        selected = next((rule for rule in document.rules.rules if rule.output == key and rule.purpose == 'calculate'), None)
        if selected is None:
            raise StratboxValueError('forecast.rule_invalid')
        if selected.authority == authority:
            return document
        rules = tuple(replace(rule, authority=authority) if rule is selected else rule for rule in document.rules.rules)
        decisions = tuple((rule.id, rule.authority) for rule in rules)
        digest = sha256(repr(decisions).encode()).hexdigest()[:16]
        version = f"{document.rules.version.partition('+')[0]}+{digest}"
        return self.apply_patch(document_id, ForecastPatch(expected_version, rules=replace(document.rules, rules=rules, version=version)))

    def evaluate(self, document_id: str) -> ForecastEvaluation:
        result = evaluate(self.load(document_id), previous=self._previous)
        self._previous = result
        return result

    def seal_revision(self, document_id: str, *, expected_version: int) -> ForecastRevision:
        result = self.evaluate(document_id)
        if type(expected_version) is not int or result.document.version != expected_version:
            raise StratboxValueError('forecast.version_conflict')
        if not result.can_seal:
            raise StratboxValueError('forecast.seal_blocked')
        return self.repository.seal_revision(result.document, expected_version=expected_version)

    def load_revision(self, revision_id: str) -> ForecastRevision:
        return self.repository.load_revision(revision_id)

    def evaluate_revision(self, revision_id: str) -> ForecastEvaluation:
        return replace(evaluate(self.load_revision(revision_id).document), revision_id=revision_id)

    def list_revisions(self, document_id: str) -> tuple[ForecastRevision, ...]:
        return self.repository.list_revisions(document_id)

    def export(self, revision_id: str, destination: str | Path, *,
               options: ForecastExportOptions = ForecastExportOptions(), overwrite: bool = False) -> ForecastExport:
        return save_xlsx(self.load_revision(revision_id), destination, options, overwrite=overwrite)

    def export_draft(self, document_id: str, destination: str | Path, *, expected_version: int | None = None,
                     options: ForecastExportOptions = ForecastExportOptions(), overwrite: bool = False) -> ForecastExport:
        document = self.load(document_id)
        if expected_version is not None and (type(expected_version) is not int or expected_version != document.version):
            raise StratboxValueError('forecast.version_conflict')
        return save_xlsx(document, destination, options, overwrite=overwrite)


__all__ = ('CellChange', 'CellEdit', 'CellKey', 'FactSelection', 'ForecastCell', 'ForecastDocument',
           'ForecastEvaluation', 'ForecastExport', 'ForecastExportOptions', 'ForecastFacts', 'ForecastFinding',
           'ForecastPatch', 'ForecastPeriod', 'ForecastRepository', 'ForecastRevision', 'ForecastRule',
           'ForecastRuleSet', 'ForecastScenario', 'ForecastWorkspace', 'HistoricalValue', 'IndicatorBinding',
           'NoteBlock', 'NumberLocale', 'PatchPreview', 'lending_forecast', 'parse_number', 'parse_period', 'subperiods')

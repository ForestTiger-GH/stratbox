"""Render admitted catalog fields only. An error message is never a data source."""

from dataclasses import asdict

from stratbox.sdk.analytical.catalog import TASKS
from stratbox.sdk.launch_settings import LaunchError


_REASONS = {
    'missing_module': 'модуль отсутствует',
    'missing_distribution': 'нет метаданных пакета',
    'missing_dependency': 'отсутствует вложенная зависимость',
    'native_import_failed': 'не загрузилась системная библиотека',
    'import_failed': 'ошибка импорта',
    'invalid_version': 'ошибка в номере версии',
    'version_incompatible': 'несовместимая версия',
    'loaded_version_mismatch': 'в памяти другая версия',
    'module_version_mismatch': 'версия модуля расходится с метаданными',
    'loaded_origin_mismatch': 'в памяти другая копия модуля',
    'shadowed_module': 'путь импорта не совпадает с пакетом',
    'invalid_source_metadata': 'некорректные метаданные исходников',
    'invalid_requirement': 'некорректное требование проекта',
    'requirement_missing': 'требование отсутствует в проекте',
    'inactive_marker': 'нет действующего требования для этой среды',
    'rar_reader_unavailable': 'недоступно чтение сжатого RAR',
}
_ACTIONS = {
    'install': 'Выберите ядро с этим пакетом или установите его в нужной среде.',
    'metadata': 'Проверьте установку пакета и его метаданные в выбранном ядре.',
    'dependencies': 'Проверьте зависимости пакета в выбранном ядре.',
    'native': 'Выберите ядро с совместимыми системными библиотеками.',
    'repair': 'Проверьте целостность установки пакета и его зависимостей.',
    'update': 'Выберите совместимое ядро или обновите пакет и перезапустите ядро.',
    'restart': 'Перезапустите ядро. Если ошибка повторится, проверьте порядок импорта.',
    'origin': 'Проверьте одноимённые локальные файлы и порядок импорта.',
    'project': 'Проверьте метаданные выбранной поставки Stratbox.',
    'reader': 'Выберите ядро с рабочим средством распаковки сжатых RAR.',
}


def _line(check):
    fields = [f'{check.distribution} ({check.group})']
    if check.purpose:
        fields.append(check.purpose)
    if check.probe:
        fields.append(check.probe)
    if check.status == 'blocked':
        fields.append(f'проверка заблокирована ({check.blocked_by})')
    elif check.status == 'deferred':
        fields.append('метаданные проверены · чтение при выборе входного файла')
    elif check.status == 'optional':
        fields.extend(('необязательно', _REASONS[check.reason]))
    elif check.status == 'failed':
        fields.append(_REASONS[check.reason])
    else:
        fields.append('готово')
    if check.installed:
        fields.append('установлено ' + check.installed)
    if check.loaded and check.loaded != check.installed:
        fields.append('загружено ' + check.loaded)
    if check.required:
        fields.append('требуется ' + check.required)
    if check.status == 'failed':
        fields.append(_ACTIONS[check.action])
    return ' · '.join(fields)


def record_requirements(state, checks):
    """Keep the same safe snapshot for initial admission, review and offline display."""
    report = state.setdefault('STARTUP', {})
    state['DEPENDENCY_CHECKS'] = tuple(dict(asdict(check), action=check.action) for check in checks)
    failed = [check for check in checks if check.status == 'failed']
    report.pop('Проверка пакетов', None)
    others = [_line(check) for check in checks if check.status != 'failed']
    if others:
        report['Проверка пакетов'] = '\n'.join(others)
    report['Ошибок библиотек'] = str(len(failed))
    if failed:
        state.update(INSTALL_VERIFIED=False, WORKSPACE_READY=False, INSTALLATION={})
        codes = {
            'update': 'RUNTIME_DEPENDENCY_INCOMPATIBLE',
            'restart': 'RUNTIME_DEPENDENCY_RESTART',
            'origin': 'RUNTIME_DEPENDENCY_ORIGIN',
            'project': 'RUNTIME_DEPENDENCY_METADATA',
            'native': 'RUNTIME_DEPENDENCY_IMPORT',
            'repair': 'RUNTIME_DEPENDENCY_IMPORT',
        }
        code = (codes.get(failed[0].action, 'RUNTIME_DEPENDENCY_MISSING')
                if len(failed) == 1 else 'RUNTIME_DEPENDENCY_FAILED')
        task = state.get('TASK')
        label = task + ' · ' if task in TASKS else ''
        issue = LaunchError(code, label + '\n'.join(_line(row) for row in failed))
        report.update({'Этап': 'Библиотеки', 'Библиотеки': str(issue), 'Готовность': 'остановлено'})
        raise issue
    report['Библиотеки'] = 'проверены для выбранного режима'
    if any(check.group == 'rar' and check.status == 'optional' for check in checks):
        print('Сжатый RAR недоступен. Можно использовать ZIP и DBF. Подробности в проверке 6.')
    return {check.module: check.installed for check in checks if check.status == 'ready'}


def catalog_failure(error):
    """Use only the public code and declared, validated lifecycle identifiers."""
    from stratbox.shared.errors import StratboxError, standard_error_catalog

    code, details = "CATALOG_ASSEMBLY_FAILED", ""
    if isinstance(error, StratboxError):
        try:
            definition = standard_error_catalog()[error.code]
            code = error.code
            if code == "domain.lifecycle_rule_scope":
                safe = definition.validate_context(error.context)
                details = "".join(f" · {key}={safe[key]}" for key in
                    ("reason", "domain_ref", "record_ref", "action_ref", "rule_ref") if key in safe)
        except Exception:
            # Even a broken error catalog must not replace the first failure.
            pass
    return (code + details + " · Обработка данных не началась. "
            "Проверьте версию исходников и откройте исправленный комплект в чистой сессии.")


def record_outcome(state, result):
    from collections.abc import Mapping

    manifest = getattr(result, "manifest", None)
    if not isinstance(manifest, Mapping):
        return
    report = state.setdefault("STARTUP", {})
    outcome, metrics = manifest.get("outcome") or {}, manifest.get("metrics") or {}
    for key, value in (("Итог расчёта", outcome.get("execution")), ("Покрытие", outcome.get("coverage")),
                       ("Выпуск выборки", metrics.get("publication_status"))):
        if isinstance(value, str) and value.isascii() and len(value) <= 48 and value.replace("_", "").isalnum():
            report[key] = value
    reader_errors = archive_diagnostics(metrics)
    if reader_errors:
        report["Чтение архивов"] = "\n".join(reader_errors)
    access = manifest.get("publisher_access") or {}
    if isinstance(access, Mapping) and access:
        rows = [item for item in access.values() if isinstance(item, Mapping)]

        def number(key):
            return sum(item[key] for item in rows if type(item.get(key)) is int and item[key] >= 0)

        scope = "сохранённый запуск" if manifest.get("reused_from") else "текущий запуск"
        report["Доступ к публикациям"] = (f"{scope} · HTTP 403 = {number('forbidden')} · "
                                         f"пропущено без отправки = {number('skipped')}")
    messages = failure_details(manifest)
    if messages:
        report["Причины"] = "\n".join(messages)
    counts = []
    for key in ("selected", "reused", "processed", "failed", "missing", "not_attempted"):
        count = metrics.get(key + "_publications")
        if type(count) is int and count >= 0:
            counts.append(f"{key}={count}")
    if not counts and isinstance(metrics.get("forms"), Mapping):
        from collections import Counter
        totals = Counter()
        for form in metrics["forms"].values():
            if not isinstance(form, Mapping):
                continue
            for issue in (form.get("issues") or {}).values():
                totals["selected"] += 1
                totals[issue.get("status", "pending")] += 1
                kind = (issue.get("original") or {}).get("kind")
                totals["reused"] += kind in {"technical", "records", "reopened_retained"}
        if totals:
            counts = [f"{key}={totals[key]}" for key in
                      ("selected", "reused", "processed", "failed", "missing", "not_attempted")]
    if counts:
        report["Публикации источника"] = " · ".join(counts)
    publication = metrics.get("publication")
    if isinstance(publication, Mapping):
        keys = ("staged", "committed", "readable", "recovered")
        flags = [f"{key}={publication[key]}" for key in keys if type(publication.get(key)) is bool]
        if flags:
            report["Выпуск выборки"] = " · ".join(flags)


def clear_outcome(report):
    for key in ("Чтение архивов", "Доступ к публикациям", "Причины", "Итог расчёта",
                "Покрытие", "Выпуск выборки", "Публикации источника",
                "Проверено файлов", "Выдача", "Отправка в браузер"):
        report.pop(key, None)


def failure_details(manifest):
    """Bounded facts only. Never copy arbitrary exception text into the saved summary."""
    from collections.abc import Mapping
    from stratbox.shared.errors import standard_error_catalog

    journal = manifest.get("journal") or {}
    events = (manifest.get("failure"), journal.get("source_state_failure"),
              *(manifest.get("diagnostics") or ())[:200])
    lines = []
    hints = {
        "journal.publication_failed": "Проверьте журнал и подтверждение выпуска перед повтором.",
        "source.evidence_required": "Проверьте происхождение и тип входного материала.",
        "cbr.escrow_table_unresolved": "Проверьте структуру публикации и дату выпуска.",
        "cbr.form_flow_period_required": "Проверьте интервал и период отчётной формы.",
    }
    for event in events:
        if not isinstance(event, Mapping):
            continue
        code = event.get("code")
        if not isinstance(code, str):
            continue
        definition = standard_error_catalog().get(code)
        if definition is None and code not in hints:
            continue
        message = code
        if code == "source_state.capacity_exhausted":
            try:
                safe = definition.validate_context(event.get("context", {}))
                message += "".join(f" · {k}={safe[k]}" for k in
                    ("dimension", "current", "required", "projected", "limit") if k in safe)
            except (TypeError, ValueError):
                pass
        elif code in hints:
            message += " · " + hints[code]
        if message not in lines:
            lines.append(message)
        if len(lines) == 8:
            break
    return tuple(lines)


def archive_diagnostics(metrics):
    """Report only validated dates, form codes and reader errors, without paths."""
    from collections.abc import Mapping
    import re

    def entries():
        failures = metrics.get('reader_failures')
        if isinstance(failures, Mapping):
            yield from failures.items()
        forms = metrics.get('forms')
        if not isinstance(forms, Mapping):
            return
        for code, report in forms.items():
            issues = report.get('issues') if isinstance(report, Mapping) else None
            if isinstance(issues, Mapping):
                for day, issue in issues.items():
                    if isinstance(issue, Mapping):
                        for diagnostic in issue.get('diagnostics') or ():
                            yield f'{day}/form-0409{code}', diagnostic

    lines = []
    for coordinate, reason in entries():
        if (isinstance(coordinate, str)
                and re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}/form-0409[0-9]{3}', coordinate)
                and reason in ('archive.rar_extractor_unavailable', 'archive.rar_provider_missing')):
            line = f'{coordinate} | {reason}'
            if line not in lines:
                lines.append(line)
            if len(lines) == 8:
                break
    if lines:
        lines.append('RAR unavailable for selected inputs. Use an admitted ZIP, DBF or verified '
                     'technical CSV pair for the same issue, or a kernel with the required reader.')
    return tuple(lines)

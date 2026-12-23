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

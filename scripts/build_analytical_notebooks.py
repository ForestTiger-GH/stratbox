"""Build Jupyter and Colab clients for one explicit public source revision."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import textwrap
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from stratbox.sdk.analytical.catalog import TASKS as SPECS


DEFAULT_PARALLELISM = 4
NOTICE = (
    "© 2026 ForestTiger-GH. All rights reserved. "
    "See `LICENSE` in the Stratbox source for terms."
)


def _parallelism(task):
    return 12 if task == 'cbr_originals' else DEFAULT_PARALLELISM


_CLIENT_TEXT = {
    'frank_rg': (
        'Stratbox_Frank_RG_Colab.ipynb', 'Frank RG report selection',
        'Open Workspace, create the displayed folders you need, copy the reports there and run the selection. '
        'The source files remain in place. ZIP delivery is optional.', '''
        expected_families  # All 14 families, or a tuple of exact family IDs
        allow_partial
        show_catalog
        max_files
        '''),
    'cbr_originals': (
        'Stratbox_CBR_File_Archiver_Colab.ipynb', 'Bank of Russia original workbooks',
        'Save each workbook directly in its source folder. Keep `ORIGINAL_NAMING="original"` for undated sources. '
        'Folders are created on delivery. `source_ids=None` selects the catalog’s '
        'fixed workbook URLs. Coverage is measured against the selected set.', '''
        source_ids  # For one catalog entry, use ("cbr.funding.dep_corp",)
        allow_partial
        '''),
    'escrow_history': (
        'Stratbox_CBR_Escrow_Colab.ipynb', 'Bank of Russia escrow history',
        'Export ten escrow measures across territories. Explicit `issues` define the requested dates '
        'within the inclusive bounds. With automatic index selection, the total inventory can remain '
        'open even with both bounds set. Offline runs can use supplied or retained issues without an index. '
        'The latest territory set requires the newest requested issue. '
        'Escrow records use one CSV per issue, for example '
        '`records/russia/authorities/cbr/project-finance/2022/2022-07-01.csv`. '
        'To publish the source as `2022-07.xlsx`, choose `ORIGINAL_NAMING="month"`.', '''
        date_from  # For example "2025-01-01"
        date_to
        issues  # Explicit publication dates, YYYY-MM-DD. For example ("2026-06-01",)
        regions_mode  # latest or custom
        custom_regions  # Exact, unique territory labels from the publications
        revision_policy
        output_format
        save_originals  # Keep the publisher file as a separate original.
        save_records  # Write a CSV per issue.
        records_only  # Build from saved records, without retrieving originals.
        allow_partial
        '''),
    'industry_apk': (
        'Stratbox_CBR_Industries_APK_Regions_Colab.ipynb', 'Bank of Russia industry and APK histories',
        'Export debt and issuance workbooks. Each series has its own publication calendar and takes '
        'its own explicit issue dates within the inclusive bounds. A missing or empty issue list uses '
        'automatic discovery for that series. For a fixed two-series comparison, set both lists.', '''
        date_from
        date_to
        series
        issues  # For example {"debt": ("2026-01-01",), "issuance": ("2026-08-01",)}
        industry_codes
        include_metadata
        geography_policy  # latest, strict or as_of
        geography_date  # Required for as_of, YYYY-MM-DD
        revision_policy
        allow_missing_values
        '''),
    'kep2': (
        'Stratbox_Rosstat_KEP_Indices_Colab.ipynb', 'Rosstat KEP2 monthly indices',
        'Upload a KEP2 workbook into the folder shown in Workspace. A filename such as `2026-09.xlsx` supplies the issue month. '
        'Set `issue` explicitly for `KEP2.xlsx` or when replaying a retained original. '
        'Choose `ORIGINAL_NAMING="month"` to publish a dated copy.', '''
        issue  # YYYY-MM, e.g. "2026-09". Specify the month for replay.
        include_evidence
        include_metadata
        include_csv
        '''),
    'dbf_csv': (
        'Stratbox_CBR_DBF_to_CSV_Colab.ipynb', 'Bank of Russia DBF to CSV',
        'Export technical CSV and field descriptions. `form_codes=None` selects discovered numeric forms. '
        'Use the displayed source folder for local files. '
        'A nonempty `dates_override` replaces both date bounds.', '''
        date_from
        date_to
        dates_override  # For example ("2026-04-01",)
        form_codes  # For example ("101",)
        probe_missing_selected_forms  # Probe each explicit form and date when using the index.
        format_preference
        default_text_encoding
        encoding_overrides  # Keys: (form, YYYY-MM-DD, DBF member name)
        strict  # Block delivery for corrupt inputs or an invalid conversion.
        allow_partial  # Keep verified exports if the publisher refuses other issues.
        save_originals  # Also keep the incoming publisher files.
        save_dbf  # Also keep the original DBF members.
        '''),
    'banking_forms': (
        'Stratbox_CBR_Forms_Semantics_Colab.ipynb', 'Bank of Russia banking form histories',
        'Export analytical workbooks by form. Forms 101, 102, 123 and 135 use bank registrations. '
        'Form 802 uses banking group registrations. Form 805 accepts both namespaces, so a bank and a '
        'group with the same registration number remain distinct subjects.', '''
        form_codes
        date_from
        date_to
        banks  # For example ((1481, "Selected bank"),)
        banking_groups  # Exact group IDs and display names, separate from bank IDs.
        # Map a selected form to (namespace, registration_id, display_label) triples.
        # For example {"135": [("cbr.bank.registration", 1481, "Selected bank")]}
        subjects_by_form
        allow_partial
        format_preference
        probe_missing_selected_forms
        save_originals  # Also keep the publisher files under originals/.
        save_models  # Keep the normalized form data.
        '''),
}

def _options(task, fields):
    defaults = SPECS[task].defaults | dict(SPECS[task].forced)
    lines = []
    for field in textwrap.dedent(fields).strip().splitlines():
        name, marker, comment = field.partition('#')
        name = name.strip()
        line = f'"{name}": {defaults[name]!r},' if name else ''
        lines.append(line + ('  ' if line and marker else '') + marker + comment)
    return '\n'.join(lines)


TASKS = {
    key: (filename, title, ','.join(SPECS[key].extras), 'rar' in SPECS[key].extras,
          description, _options(key, fields))
    for key, (filename, title, description, fields) in _CLIENT_TEXT.items()
}

TASK_GUIDE = {
    'frank_rg': ('Registered source folders by report family',
                 'Selected original reports, selection report and optional CSV',
                 'All modes use local files. `expected_families=None` selects all 14 families. '
                 'Supply a tuple of exact family IDs for a subset'),
    'cbr_originals': ('Fixed catalog workbook URLs or retained copies. '
                      'For one source, set `source_ids=("cbr.funding.dep_corp",)`',
                      'Original workbooks and collection report',
                      'Use validate to recheck available files. Offline and rebuild use local inputs'),
    'escrow_history': ('Publisher, retained copies or local workbooks by issue. '
                       'For example, select `issues=("2026-06-01",)`',
                       'Ten-sheet XLSX',
                       'Index discovery gives an observed inventory. Explicit issues give a fixed selection. '
                       'Offline and rebuild use local or retained inputs'),
    'industry_apk': ('Publisher, retained copies or local workbooks by series. '
                     'Set dates per series in `issues` for a fixed comparison',
                     'APK and total debt and issuance books',
                     'Offline and rebuild use local or retained inputs'),
    'kep2': ('Local KEP2 XLSX. Use YYYY-MM.xlsx or set `issue` for KEP2.xlsx',
             'Monthly XLSX and optional CSV',
             'Specify the issue for replay. Set `ORIGINAL_NAMING="month"` to publish the workbook as YYYY-MM.xlsx'),
    'dbf_csv': ('Publisher index, retained copies or local RAR, ZIP or DBF files. '
                'Use the displayed source folder',
                'Readable CSV files with preservation sidecars and a collection report',
                '`dates_override=("2026-04-01",)` replaces the bounds and `form_codes=("101",)` '
                'selects one form. With index discovery, set `probe_missing_selected_forms=True` to check '
                'every selected form and date'),
    'banking_forms': ('Publisher, retained copies or local form files. '
                      'For `135-20261101.dbf`, set form `135` and both date bounds to `2026-11-01`',
                      'Form-specific XLSX books and forms report',
                      'Offline and rebuild use local or retained inputs. '
                      'Use `subjects_by_form` for exact namespaced registrations. Export forms 134 and 803 through DBF to CSV'),
}

COMMON_SETTINGS = '''
from os import environ
from pathlib import Path
import sys

TASK = {task!r}
REVISION = {revision!r}
IN_COLAB = ("google.colab" in sys.modules or "google.colab._kernel" in sys.modules)
MANUAL_INPUTS = {{}}  # Только выбранные оригиналы. При просмотре укажите относительный путь и None.
STARTUP = {{}}
REQUIRE_SHARED = False
HOST_DIRECTORY = False
DATA_ROOT = Path("/content") if IN_COLAB else None
NETWORK = "offline" if environ.get("STRATBOX_HOST_POLICY") == "offline" else "cbr"
RUN_MODE = "offline" if NETWORK == "offline" else "update"
REUSE = "missing" if IN_COLAB else "validate"  # "missing" — только заполнение пропусков.
OPEN_RUN_ID = None  # Reopen saved results without installation or acquisition.
RESUME_PUBLICATION = False  # Explicitly publish this saved run to the shared directory.
PREFLIGHT_ONLY = {preview}environ.get("STRATBOX_PREVIEW_ONLY") == "1"
MAX_PARALLEL = {parallelism}
AUTO_DOWNLOAD = False  # Offer individual files to a Colab browser.
RAISE_ON_FAILURE = IN_COLAB
HTTP_POLICY = "auto"
PROVIDER_DISCOVERY = True
PROVIDERS = None
INSTALL_VERIFIED = WORKSPACE_READY = False
if IN_COLAB and DATA_ROOT == Path("/content"):
    print("Temporary Colab storage. Export your selected results before leaving this runtime.")
'''

SETTINGS = COMMON_SETTINGS + '''
DISCOVER = False  # Allow index requests during preflight if network policy permits.
FILE_PREVIEW_LIMIT = 12  # Per section. Set None for a full list.
EXTRACTED_NAMING = "original"  # Use "dated" to distinguish repeated DBF names with save_dbf=True.
# Dated names require a publication date. Keep "original" for undated sources.
ORIGINAL_NAMING = "original"  # original, year, month, day, prefix-year, prefix-month or prefix-day
ORIGINAL_PREFIX = None  # With a prefix preset, use the source slot or enter a label, e.g. "escrow".
DOWNLOAD_ZIP = False  # True to package this run's selection for a temporary download.
ZIP_FOLDER = None  # Or choose a published folder, e.g. "originals/russia/authorities/cbr/funding".
ZIP_MEMBER_IDS = None  # Optional list of full relative paths within ZIP_FOLDER.
SHOW_PROGRESS = True
PROGRESS_DETAIL = "standard"  # compact, standard, detailed
PROGRESS_POLL_SECONDS = 1.0
KEEP_OPEN = False  # Advanced interactive use only. Close with close_workspace().
OPTIONS = {{
{options}
}}
'''

REGIONAL_FILENAME = 'Stratbox_Regional_Mart.ipynb'
REGIONAL_SETTINGS = COMMON_SETTINGS + '''
PROFILE = {profile!r}  # ru-macro or ru-core
AS_OF = None  # Information cutoff, YYYY-MM-DD. Defaults to today in Moscow.
DATE_TO = None  # Last closed month to display. Example: "2026-01-31".
NETWORK_TARGETS = None  # Retry only listed targets, e.g. ["cbr.funding.funds_org"]. Preserve local inputs.
COVERAGE_ZIP = False  # Export the books and coverage.json together to a temporary directory.
ARCHIVE_FOLDER = None  # Colab — дополнительный каталог архивных CSV. В Jupyter используйте общую папку.
ALLOW_PARTIAL = {allow_partial!r}  # Preserve earlier complete books if inputs are missing.
REPLAY = False
OPTIONS = {{}}
'''

_READER = (Path(__file__).resolve().parents[1] / "src/stratbox/sdk/launch_settings.py").read_text(
    encoding="utf-8").split("# End bootstrap")[0]

START = r'''
@READER@
_FILE_CHECKS = ("Политика", "Файл", "Расположение", "Владельцы и права", "Чтение файла", "Формат")
STARTUP = dict.fromkeys(("Python", "Среда", *_FILE_CHECKS, "Параметры Git", "Доступ Git",
                         "Stratbox", "Расширение", "Рабочее состояние", "Библиотеки", "Пространство данных",
                         "Чтение", "Право публикации", "Готовность", "Публикация"), "не проверено")
STARTUP["Этап"] = "Python"


def _stage(name):
    STARTUP["Этап"] = name


def _tree_digest(project):
    from hashlib import sha256
    h = sha256()
    if project.resolve() != project:
        raise LaunchError("SOURCE_INCOMPATIBLE", "Проверьте каталог исходников.")
    for p in sorted(project.rglob("*")):
        name = p.relative_to(project)
        if p.is_symlink():
            raise LaunchError("SOURCE_INCOMPATIBLE", "Ссылки в исходниках запрещены.")
        if p.is_dir() or "__pycache__" in name.parts:
            continue
        if not p.is_file() or p.suffix in (".pyc", ".pyo"):
            raise LaunchError("SOURCE_INCOMPATIBLE", "Недопустимый файл в исходниках.")
        h.update(name.as_posix().encode() + b"\0" + sha256(p.read_bytes()).digest())
    return h.hexdigest()


def _hosted_source(home):
    import tempfile
    from urllib.request import urlopen
    from zipfile import ZipFile
    from shutil import copyfileobj

    root = home / ("stratbox-" + REVISION)
    if home.resolve() != home:
        raise LaunchError("SOURCE_INCOMPATIBLE", "Проверьте каталог исходников.")
    marker = globals().get("_STRATBOX_HOSTED_TREE")
    if marker is not None:
        previous = globals().get("_STRATBOX_HOSTED_ROOT")
        if (not isinstance(previous, Path) or previous.name != root.name
                or previous.resolve() != previous or not previous.is_relative_to(home)
                or not previous.is_dir() or marker != (REVISION, _tree_digest(previous))):
            raise LaunchError("SOURCE_INCOMPATIBLE", "Копия исходников не подтверждена. Начните чистую сессию Colab.")
        return previous
    if (NETWORK not in ("registered", "cbr") or RUN_MODE not in ("update", "refresh")
            or HTTP_POLICY != "auto" or OPEN_RUN_ID is not None or RESUME_PUBLICATION
            or PREFLIGHT_ONLY):
        raise LaunchError("SOURCE_INCOMPATIBLE", "Для этого режима требуется распакованная публичная версия Stratbox. В Colab начните с онлайн-запуска в чистой сессии.")
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=home) as tmp:
        archive = Path(tmp) / "sources.zip"
        url = "https://codeload.github.com/ForestTiger-GH/stratbox/zip/" + REVISION
        with urlopen(url, timeout=90) as response, archive.open("xb") as out:
            while chunk := response.read(1024 * 1024):
                if out.tell() + len(chunk) > 128 * 1024**2:
                    raise LaunchError("SOURCE_INCOMPATIBLE", "Превышен размер публичной поставки.")
                out.write(chunk)
        with ZipFile(archive) as files:
            total = 0
            for row in files.infolist():
                folder, _, name = row.filename.partition("/")
                if folder != root.name or row.is_dir():
                    continue
                if name not in ("pyproject.toml", "LICENSE") and not name.startswith("src/stratbox/"):
                    continue
                total += row.file_size
                if (total > 256 * 1024**2 or "\\" in name or row.external_attr >> 28 == 10
                        or any(p in ("", ".", "..") for p in name.split("/"))):
                    raise LaunchError("SOURCE_INCOMPATIBLE", "Неверная структура публичного ZIP.")
                dest = Path(tmp, folder, name)
                dest.parent.mkdir(parents=True, exist_ok=True)
                with files.open(row) as source, dest.open("xb") as out:
                    copyfileobj(source, out)
        candidate = Path(tmp) / root.name
        if not (candidate / "src/stratbox/sdk/notebook_source.py").is_file():
            raise LaunchError("SOURCE_INCOMPATIBLE", "Неполный ZIP Stratbox.")
        digest = _tree_digest(candidate)
        # A previous kernel's files are neither trusted nor removed.
        if root.exists() or root.is_symlink():
            root = Path(tempfile.mkdtemp(prefix="session-", dir=home)) / root.name
        candidate.rename(root)
        globals()["_STRATBOX_HOSTED_ROOT"] = root
        globals()["_STRATBOX_HOSTED_TREE"] = (REVISION, digest)
    return root


def _bootstrap_settings(binding=None):
    if binding is None:
        binding = resolve_settings(environ, Path.home(), report=STARTUP)
    fields = {"GITLAB_PAT_TOKEN", "GIT_CORE", "GIT_HOST", "GIT_CORE_BRANCH", "GIT_HOST_BRANCH",
              "GIT_CORE_COMMIT", "GIT_HOST_COMMIT"}
    return read_settings(binding, fields, report=STARTUP)


class _Projects(dict):
    pins = None


def _source_settings(private=None):
    import re
    from urllib.parse import urlsplit
    if private is None:
        private = _bootstrap_settings()
    supplied = {k.removeprefix("STRATBOX_"): v for k, v in environ.items() if k.startswith("STRATBOX_GIT_")}
    if supplied and private.keys() - {"GITLAB_PAT_TOKEN"}:
        raise LaunchError("CONFIG_AMBIGUOUS", "Выберите один источник параметров Git.")
    settings = supplied or private
    core = settings.get("GIT_CORE", "")
    host = settings.get("GIT_HOST", "")
    if not core and (host or supplied or private.keys() - {"GITLAB_PAT_TOKEN"}):
        raise LaunchError("CONFIG_MISSING_KEY", "Укажите STRATBOX_GIT_CORE.")
    if not host and any(k.startswith("GIT_HOST") for k in settings):
        raise LaunchError("CONFIG_MISSING_KEY", "Укажите STRATBOX_GIT_HOST для второго проекта.")
    urls = ((core, host) if host else (core,)) if core else ()
    sources = _Projects()
    server = None
    for role, url in zip(("core", "host"), urls):
        if not re.fullmatch(r"https://[A-Za-z0-9._-]+(?::[0-9]{1,5})?/(?:[A-Za-z0-9._-]+/)*[A-Za-z0-9._-]+", url):
            raise LaunchError("CONFIG_INVALID_VALUE", "Ожидается HTTPS-адрес проекта Git без пароля и параметров.")
        parts = urlsplit(url)
        if any(p in (".", "..") for p in parts.path.split("/")) or server not in (None, parts.netloc):
            raise LaunchError("CONFIG_INVALID_VALUE", "Проверьте пути и общий сервер источников.")
        server = parts.netloc
        branch = settings.get("GIT_" + role.upper() + "_BRANCH", "")
        if branch and (not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_./-]*", branch)
                       or ".." in branch or "//" in branch or branch.endswith(("/", ".", ".lock"))):
            raise LaunchError("CONFIG_INVALID_VALUE", "Проверьте имя ветки Git.")
        sources[role] = (url, branch)
    if len(set(urls)) != len(urls):
        raise LaunchError("CONFIG_INVALID_VALUE", "Для объединённого проекта укажите только адрес ядра.")
    pins = {k: settings.get("GIT_" + k.upper() + "_COMMIT") for k in ("core", "host")}
    pins = {k: v for k, v in pins.items() if v is not None}
    if pins and (pins.keys() != sources.keys() or any(not re.fullmatch("[0-9a-f]{40}", p) for p in pins.values())):
        raise LaunchError("CONFIG_INVALID_VALUE", "Зафиксируйте все ревизии одновременно.")
    sources.pins = pins
    return sources


def _personal_token(private=None):
    values = [environ[k] for k in ("GITLAB_PAT_TOKEN", "STRATBOX_GITLAB_PAT_TOKEN") if environ.get(k)]
    if private is None:
        private = _bootstrap_settings()
    if private.get("GITLAB_PAT_TOKEN"):
        values.append(private["GITLAB_PAT_TOKEN"])
    if len(values) > 1:
        raise LaunchError("CONFIG_AMBIGUOUS", "Выберите один источник авторизации Git.")
    return values[0] if values else ""


def _git_call(folder, config, args, label, payload=None, timeout=90):
    import subprocess
    env = {k: v for k, v in environ.items()
           if k.upper() in {"HOME", "PATH", "USER", "LOGNAME", "TMPDIR", "TMP", "TEMP", "SYSTEMROOT",
                            "XDG_CONFIG_HOME", "XDG_RUNTIME_DIR", "SSL_CERT_FILE", "SSL_CERT_DIR",
                            "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "ALL_PROXY", "DBUS_SESSION_BUS_ADDRESS"}}
    for key in ("GIT_SSL_CAINFO", "GIT_SSL_CAPATH"):
        if environ.get(key):
            env[key] = environ[key]
    env.update(GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="https", LC_ALL="C")
    import os
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_CEILING_DIRECTORIES=str(folder))
    try:
        job = subprocess.run(["git", "-c", "credential.useHttpPath=true", "-c", "http.sslVerify=true", "-c", "http.followRedirects=false",
                              "-c", "core.hooksPath=" + str(folder / "no-hooks"), *config, *args],
                             cwd=folder, env=env, input=payload if payload is not None else b"",
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    except FileNotFoundError:
        raise LaunchError("GIT_UNAVAILABLE", "Из этого ядра недоступен клиент Git. Проверьте выбранное окружение.") from None
    except subprocess.TimeoutExpired:
        raise LaunchError("GIT_UNAVAILABLE", label + ". Истекло время ожидания Git.") from None
    except OSError:
        raise LaunchError("GIT_UNAVAILABLE", label + ". Среда запретила запуск Git.") from None
    if job.returncode:
        reason = job.stderr.lower()
        if args[0] == "credential-cache":
            hint = "Недоступно временное хранилище доступа Git. Проверьте git-credential-cache."
        elif b"certificate" in reason or b"ssl" in reason:
            hint = "Проверьте доверие к сертификату сервера."
        elif b"authentication" in reason or b"403" in reason or b"401" in reason or b"username" in reason:
            hint = "Проверьте срок действия личного токена и права на чтение проекта."
        elif b"resolve host" in reason or b"connect to" in reason:
            hint = "Сервер Git недоступен из текущего ядра."
        elif job.returncode == 2 or b"not found" in reason or b"404" in reason:
            hint = "Проверьте проект, выбранную ветку и право чтения."
        else:
            hint = "Не удалось получить или проверить исходники. Код Git " + str(job.returncode) + "."
        code = ("GIT_AUTH_FAILED" if any(word in reason for word in
                (b"authentication", b"403", b"401", b"username")) else
                "GIT_UNAVAILABLE" if args[0] == "credential-cache" or b"connect to" in reason
                or b"resolve host" in reason else "GIT_PROJECT_UNAVAILABLE")
        raise LaunchError(code, label + ". " + hint) from None
    return job.stdout


def _git_sources(sources, private=None):
    import re
    import shlex
    import tempfile
    from urllib.parse import urlsplit

    pins = getattr(sources, "pins", None)
    previous = globals().get("_STRATBOX_SOURCE_SESSION")
    if previous and previous[0] != sources:
        raise LaunchError("SOURCE_INCOMPATIBLE", "Изменились источники. Перезапустите только эту сессию.")
    if environ.get("STRATBOX_HOST_POLICY") == "offline":
        if previous and pins and pins != previous[1]:
            raise LaunchError("SOURCE_INCOMPATIBLE", "Проверьте закреплённые версии и перезапустите ядро.")
        if previous:
            return previous[2], dict(previous[1])
        raise LaunchError("GIT_PROJECT_UNAVAILABLE", "Политика среды запрещает получение кода из Git. Нужна доступная локальная копия.")
    roles = {"core": "Ядро", "host": "Расширение"}
    with tempfile.TemporaryDirectory(prefix="sb-git-") as work:
        root = Path(work).resolve()
        socket = str(root / "auth")
        config = []
        use_cache = False
        def call(args, role, timeout=90):
            return _git_call(root, config, args, roles[role], timeout=timeout)

        try:
            token = _personal_token(private)
            if token:
                if any(c.isspace() or not c.isprintable() for c in token) or len(token) > 4096:
                    raise LaunchError("SOURCE_INCOMPATIBLE", "Проверьте формат личного токена Git.")
                config = ["-c", "credential.helper=", "-c", "credential.useHttpPath=true",
                          "-c", "credential.helper=cache --socket=" + shlex.quote(socket)]
                use_cache = True
                for url, _ in sources.values():
                    parts = urlsplit(url)
                    secret = ("protocol=https\nhost=" + parts.netloc + "\npath=" + parts.path[1:]
                              + "\nusername=oauth2\npassword=" + token + "\n\n").encode()
                    _git_call(root, ["-c", "credential.useHttpPath=true"],
                              ["credential-cache", "--socket=" + socket, "--timeout=600", "store"],
                              "Авторизация Git", payload=secret, timeout=15)
                    del secret
                del token
            for attempt in range(2):
                commits = {}
                for role, (url, branch) in sources.items():
                    ref = "refs/heads/" + branch if branch else "HEAD"
                    listing = call(["ls-remote", "--exit-code", url, ref], role)
                    matches = [line.split(b"\t")[0] for line in listing.splitlines()
                               if line.endswith(b"\t" + ref.encode())]
                    if len(matches) != 1 or not re.fullmatch(rb"(?:[a-f0-9]{40}|[a-f0-9]{64})", matches[0]):
                        raise LaunchError("SOURCE_INCOMPATIBLE", roles[role] + ". Нельзя определить ревизию выбранной ветки.")
                    commits[role] = matches[0].decode("ascii")
                if pins and pins != commits:
                    raise LaunchError("SOURCE_INCOMPATIBLE", "Ревизии в Git отличаются от разрешённой пары.")
                if previous:
                    if commits != previous[1]:
                        changes = [roles[k] + " " + previous[1][k][:12] + " → " + sha[:12]
                                   for k, sha in commits.items() if previous[1].get(k) != sha]
                        raise LaunchError("SOURCE_INCOMPATIBLE", " · ".join(changes) + ". Перезапустите эту сессию и выполните всё.")
                    return previous[2], dict(commits)
                if any(k == "stratbox" or k.startswith("stratbox.") for k in tuple(sys.modules)):
                    raise LaunchError("SOURCE_INCOMPATIBLE", "В памяти уже есть Stratbox. Перезапустите только эту сессию.")
                owner = tempfile.TemporaryDirectory(prefix="sb-session-")
                keep = False
                try:
                    base = Path(owner.name).resolve()
                    for role, (url, branch) in sources.items():
                        folder = base / ("stratbox" if role == "core" else "stratbox-host")
                        args = ["clone", "--quiet", "--depth=1", "--no-tags", "--single-branch"]
                        if branch:
                            args.extend(["--branch", branch])
                        call([*args, "--", url, str(folder)], role, 240)
                        head = call(["-C", str(folder), "rev-parse", "--verify", "HEAD"], role)
                        if head.strip() != commits[role].encode():
                            break
                    else:
                        project = _checkout_pair(base, "host" in sources)
                        globals()["_STRATBOX_SOURCE_SESSION"] = (dict(sources), dict(commits), project, owner)
                        keep = True
                        return project, commits
                finally:
                    if not keep:
                        owner.cleanup()
            raise LaunchError("SOURCE_INCOMPATIBLE", "Ветки изменились при загрузке. Повторите запуск.")
        finally:
            if use_cache:
                try:
                    _git_call(root, [], ["credential-cache", "--socket=" + socket, "exit"],
                              "Завершение доступа Git", timeout=10)
                except RuntimeError:
                    pass


def _checkout_pair(base, separate):
    import re

    def roots(repo):
        if (repo / "src").is_dir():
            return [repo]
        return [repo, *(p for p in repo.iterdir() if p.name != ".git" and p.is_dir() and not p.is_symlink())]

    def hosts(project):
        return [p for pattern in ("stratbox_*/_stratbox_runtime.py", "stratbox-*/src/stratbox_*/_stratbox_runtime.py")
                for p in (project / "src").glob(pattern)
                if p.is_file() and (p.parent / "__init__.py").is_file()]

    candidates = [p for p in roots(base / "stratbox")
                  if (p / "pyproject.toml").is_file() and (p / "src/stratbox/__init__.py").is_file()]
    if len(candidates) != 1:
        raise LaunchError("SOURCE_INCOMPATIBLE", "Ядро. Проверьте ветку, pyproject.toml и src/stratbox в проекте Git.")
    project, = candidates
    if separate:
        repo = base / "stratbox-host"
        matches = [m for p in roots(repo) for m in hosts(p)]
        if len(matches) != 1 or hosts(project):
            raise LaunchError("SOURCE_INCOMPATIBLE", "Проверьте наличие ровно одного расширения среды в двух проектах.")
        marker, = matches
        package = marker.parent.name
        if not re.fullmatch(r"stratbox_[a-z][a-z0-9_]*", package) or marker.resolve() != marker:
            raise LaunchError("SOURCE_INCOMPATIBLE", "Проверьте структуру исходников расширения.")
        final = base / package.replace("_", "-")
        if final != repo:
            repo.rename(final)
    elif not hosts(project):
        raise LaunchError("CONFIG_MISSING_KEY", "Укажите STRATBOX_GIT_HOST для второго проекта или проверьте объединённый src.")
    elif len(hosts(project)) != 1:
        raise LaunchError("SOURCE_INCOMPATIBLE", "В объединённом проекте ожидается одно расширение среды внутри src.")
    return project


def _start():
    import importlib.util
    import re
    if sys.version_info < (3, 11):
        raise LaunchError("SOURCE_INCOMPATIBLE", "Выберите Python 3.11 или новее.")
    STARTUP["Python"] = sys.version.split()[0]
    _stage("Среда")
    import tomllib
    if TASK != @TASK@ or REVISION != @PIN@:
        raise LaunchError("SOURCE_INCOMPATIBLE", "Выполните первую ячейку этого блокнота.")
    hosted = (IN_COLAB and "google.colab._kernel" in sys.modules and Path("/content").is_dir()
              and bool(environ.get("COLAB_RELEASE_TAG") or environ.get("COLAB_BACKEND_VERSION"))
              and not any(k in environ for k in ("STRATBOX_HOST_POLICY", "STRATBOX_APPROVED_BUILD",
                                                   "STRATBOX_MANAGED_FORMAT", "STRATBOX_HOME",
                                                   "STRATBOX_GIT_CORE", "STRATBOX_GIT_HOST", "STRATBOX_PROFILE",
                                                   "STRATBOX_SETTINGS_FILE", "STRATBOX_STATE_DIRECTORY",
                                                   "STRATBOX_LAUNCH", "STRATBOX_DATA_ROOT")))
    if (environ.get("STRATBOX_DEVELOPMENT") == "1" and "get_ipython" not in globals()
            and not any(k in environ for k in ("STRATBOX_PROFILE", "STRATBOX_MANAGED_FORMAT", "STRATBOX_LAUNCH"))
            and not IN_COLAB and "stratbox" in sys.modules and "STRATBOX_HOST_POLICY" not in environ):
        from stratbox.sdk import notebook
        if DATA_ROOT is None:
            globals()["DATA_ROOT"] = Path.home() / "stratbox-data"
        return notebook.open_client(globals(), task=TASK, interface=1, revision=REVISION)
    if IN_COLAB and (not hosted or any(k.startswith(("STRATBOX_GIT_", "FILESTORE_", "STRATBOX_FILESTORE_"))
                                        or k in {"GITLAB_PAT_TOKEN", "STRATBOX_GITLAB_PAT_TOKEN"} for k in environ)):
        raise LaunchError("SOURCE_INCOMPATIBLE", "Не удалось подтвердить размещённую сессию Colab. Загрузка отключена.")
    source_commits = binding = None
    STARTUP["Среда"] = "Colab" if hosted else "Jupyter"
    if hosted:
        _stage("Stratbox")
        project = _hosted_source(Path("/content/StrategyBox"))
    else:
        launch = environ.get("STRATBOX_LAUNCH", "shared")
        if launch not in {"shared", "local", "installed"}:
            raise LaunchError("SOURCE_INCOMPATIBLE", "Проверьте режим запуска.")
        if launch == "shared" and "STRATBOX_DATA_ROOT" in environ:
            raise LaunchError("SOURCE_INCOMPATIBLE", "Среда указала несколько назначений.")
        if launch != "shared" and any(k in environ for k in (
                "STRATBOX_GIT_CORE", "STRATBOX_GIT_HOST", "STRATBOX_MANAGED_FORMAT",
                "STRATBOX_PROFILE", "STRATBOX_PROFILE_SHA256", "STRATBOX_SETTINGS_FILE",
                "STRATBOX_STATE_DIRECTORY")):
            raise LaunchError("SOURCE_INCOMPATIBLE", "Конфликт настроек рабочей среды.")
        if launch == "installed":
            if not (sys.flags.isolated and environ.get("STRATBOX_HOST_POLICY") == "offline"
                    and environ.get("STRATBOX_PREVIEW_ONLY") == "1"):
                raise LaunchError("SOURCE_INCOMPATIBLE", "Требуется изолированная проверка.")
            from stratbox.sdk import notebook
            globals().update(DATA_ROOT=Path(environ["STRATBOX_DATA_ROOT"]), HOST_DIRECTORY=True,
                             PROVIDER_DISCOVERY=False)
            return notebook.open_client(globals(), task=TASK, interface=1, revision=REVISION)
        sources = private = {}
        local = environ.get("STRATBOX_HOME")
        if launch == "shared":
            _stage("Политика")
            managed = any(k in environ for k in ("STRATBOX_PROFILE", "STRATBOX_MANAGED_FORMAT", "STRATBOX_PROFILE_SHA256"))
            if managed and (local or "STRATBOX_GIT_CORE" in environ):
                STARTUP["Политика"] = "политика платформы" if _launch_policy() else "личный доступ"
                for label in _FILE_CHECKS[1:]:
                    STARTUP[label] = "по профилю среды"
            else:
                binding = _notebook_settings(environ, STARTUP)
                STARTUP["Файл"] = "выбран" if binding[0] else "отсутствует"
                if binding[0]:
                    private = _bootstrap_settings(binding)
            _stage("Параметры Git")
            sources = _source_settings(private)
        if sources and local:
            raise LaunchError("CONFIG_AMBIGUOUS", "Выберите один источник кода.")
        if sources:
            STARTUP["Параметры Git"] = "получены"
            _stage("Доступ Git")
            try:
                project, source_commits = _git_sources(sources, private)
            finally:
                private.clear()
            STARTUP["Доступ Git"] = ("повторно из памяти" if environ.get("STRATBOX_HOST_POLICY") == "offline"
                                     else "чтение проектов подтверждено")
        elif local:
            _stage("Stratbox")
            home = Path(environ["STRATBOX_HOME"]).expanduser()
            if not home.is_absolute() or not home.is_dir():
                raise LaunchError("SOURCE_INCOMPATIBLE", "Проверьте явно заданный путь STRATBOX_HOME.")
            if (home / "src/stratbox/__init__.py").is_file() and (home / "pyproject.toml").is_file():
                choices = [home]
            else:
                choices = [p for p in home.iterdir() if p.is_dir()
                           and re.fullmatch("stratbox(-(main|master|[0-9a-f]{40}))?", p.name)]
            if len(choices) != 1 or choices[0].is_symlink():
                raise LaunchError("SOURCE_INCOMPATIBLE", "В STRATBOX_HOME должна быть ровно одна папка stratbox.")
            project = choices[0]
        else:
            code = "CONFIG_NOT_FOUND" if binding and binding[0] is None else "CONFIG_MISSING_KEY"
            raise LaunchError(code, "Проверьте ~/keys/stratbox.env. Для двух проектов нужны STRATBOX_GIT_CORE и STRATBOX_GIT_HOST. Для локальных исходников задайте STRATBOX_HOME.")
    _stage("Stratbox")
    project = project.resolve()
    source = project / "src/stratbox"
    entry = source / "__init__.py"
    if (not (source / "sdk/notebook_source.py").is_file() or not (project / "pyproject.toml").is_file()
            or not entry.is_file() or source.resolve() != source or entry.is_symlink()
            or tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8-sig"))["project"]["name"] != "stratbox"):
        raise LaunchError("SOURCE_INCOMPATIBLE", "Неполный или устаревший проект Stratbox. Проверьте выбранную версию.")
    for key, loaded in tuple(sys.modules.items()):
        if key == "stratbox" or key.startswith("stratbox."):
            file = getattr(loaded, "__file__", None)
            locations = [file] if file else tuple(getattr(loaded, "__path__", ()))
            if not locations or not all(Path(p).resolve().is_relative_to(source) for p in locations):
                raise LaunchError("SOURCE_INCOMPATIBLE", "В памяти другая копия Stratbox. Перезапустите эту сессию и выполните всё.")
    if "stratbox" not in sys.modules:
        spec = importlib.util.spec_from_file_location("stratbox", entry)
        module = importlib.util.module_from_spec(spec)
        sys.modules["stratbox"] = module
        try:
            spec.loader.exec_module(module)
        except BaseException:
            sys.modules.pop("stratbox", None)
            raise
    version = getattr(sys.modules["stratbox"], "__version__", "")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or tuple(map(int, version.split("."))) < (26, 1223, 1555):
        raise LaunchError("SOURCE_INCOMPATIBLE", "Требуется Stratbox 26.1223.1555 или новее. Проверьте выбранную ветку и сессию.")
    STARTUP["Stratbox"] = version
    if hosted or launch != "shared":
        for label in (*_FILE_CHECKS, "Параметры Git", "Доступ Git", "Расширение"):
            STARTUP[label] = "не требуется"
    if not hosted and launch == "shared":
        _stage("Расширение")
    from stratbox.sdk.notebook_source import open_source
    return open_source(globals(), interface=2, project=project, hosted=hosted, task=TASK, revision=REVISION,
                       source_commits=source_commits, settings_binding=binding)


if globals().get("client") is not None:
    client.close(globals())
client = None
INSTALL_VERIFIED = WORKSPACE_READY = False
result = task_handle = preflight = run_id = PUBLICATION = None
books = replay_books = PUBLISHED_PATHS = ()
INSTALLATION = {}
DEPENDENCY_CHECKS = ()
print("Шаг 2 · загрузка Stratbox и проверка среды…", flush=True)
try:
    client = _start()
except Exception as failure:
    stage = STARTUP["Этап"]
    if globals().get("environ", {}).get("STRATBOX_DEVELOPMENT") == "1" and "get_ipython" not in globals():
        raise
    import sys
    sdk = sys.modules.get("stratbox.sdk.launch_settings")
    if isinstance(failure, (LaunchError, getattr(sdk, "LaunchError", LaunchError))):
        STARTUP.update(getattr(failure, "checks", {}))
        if failure.code.startswith("STATE_"):
            stage = "Рабочее состояние"
        elif failure.code.startswith("CONFIG_POLICY_") and failure.code != "CONFIG_POLICY_MISMATCH":
            stage = "Политика"
        elif failure.code in {"CONFIG_OWNER", "CONFIG_FILE_PERMISSIONS", "CONFIG_DIRECTORY_PERMISSIONS",
                              "CONFIG_POLICY_MISMATCH"} and getattr(failure, "checks", None):
            stage = "Владельцы и права"
        elif failure.code in {"CONFIG_INVALID_LINE", "CONFIG_DUPLICATE_KEY", "CONFIG_ENCODING", "CONFIG_TOO_LARGE"}:
            stage = "Формат"
        elif failure.code == "CONFIG_MISSING_KEY" and stage in {"Расширение", "Пространство данных"}:
            stage = "Параметры доступа"
        STARTUP["Этап"] = stage
        if stage == "Параметры Git" and STARTUP["Доступ Git"] == "не проверено":
            STARTUP["Доступ Git"] = "не выполнялся"
        if stage in _FILE_CHECKS:
            if STARTUP["Чтение файла"] == "не проверено":
                STARTUP["Чтение файла"] = "заблокировано"
            if STARTUP["Доступ Git"] == "не проверено":
                STARTUP["Доступ Git"] = "не выполнялся"
        issue = str(failure)
    elif isinstance(failure, NameError) and stage == "Python":
        issue = "CONFIG_MISSING_KEY · Выполните ячейку 1."
    elif isinstance(failure, ImportError):
        issue = "RUNTIME_DEPENDENCY_MISSING · Проверьте библиотеки выбранного ядра Python."
    elif stage == "Пространство данных":
        issue = "STORAGE_CONNECTION_FAILED · Проверьте доступ и профиль подключения."
    else:
        issue = "SOURCE_INCOMPATIBLE · Проверьте версии, профиль и выбранное ядро Python."
    STARTUP[stage] = issue
    if "Действие 2" in STARTUP:
        for label, action in STARTUP.items():
            if label.startswith("Действие "):
                print(label, "·", action)
    if STARTUP.get("Среда") == "Colab" and DEPENDENCY_CHECKS:
        needed = sorted({row["distribution"] + (row.get("required") or "")
                         for row in DEPENDENCY_CHECKS
                         if row["status"] == "failed" and row["distribution"] != "stratbox"
                         and row["reason"] in ("missing_module", "missing_distribution", "version_incompatible")})
        if needed:
            print("В отдельной ячейке Colab можно выполнить команду, затем перезапустить сессию:")
            print("%pip install " + " ".join(repr(item) for item in needed))
    STARTUP["Готовность"] = "остановлено"
    raise RuntimeError(stage + " · " + issue) from None
STARTUP["Готовность"] = "выполните проверку 3"


def close_workspace():
    client.close(globals())
'''.replace('@READER@', _READER)

CHECK = "## 2. Загрузка и проверка\n\nЕсли запуск остановился, выполните ячейку 6 в том же ядре. Она покажет этап, результаты проверки прав и совместимость библиотек для выбранного режима. Если библиотека уже обновлена, перезапустите ядро и повторите шаги 1–3. Для личного `~/keys/stratbox.env` задайте `0600`. В общем режиме Jupyter папка `keys` должна принадлежать вам и исключать общую запись. Для стандартного пути предполагается изоляция HOME площадкой. Явная политика площадки имеет приоритет. В Jupyter нажмите **Выполнить всё**. Для каждого блокнота используйте отдельную сессию Python 3.11+. При старте проверяются версии в Git. Библиотеки берутся из текущего Python. Когда в работающей сессии доступно обновление, перезапустите только эту сессию. Для проверки без публикации задайте `PREFLIGHT_ONLY = True`. После расчёта проверьте статус отправки и `PUBLISHED_PATHS`.\n\nВ Colab используется тот же чистый шаблон. При первом онлайн-запуске загружается закреплённая открытая версия. Содержимое `/content` временное."

WORKSPACE = '''
if globals().get("client") is not None and globals().get("INSTALL_VERIFIED"):
    import time
    from threading import Event, Thread

    def review_with_status():
        stop = Event()
        started = time.monotonic()

        def progress():
            while not stop.wait(15):
                print("Шаг 3 ·", STARTUP.get("Этап", "проверка"),
                      "·", int(time.monotonic() - started), "с", flush=True)

        print("Шаг 3 · проверка рабочей области и входных файлов…", flush=True)
        worker = Thread(target=progress, daemon=True)
        worker.start()
        try:
            client.review(globals())
        finally:
            stop.set()
            worker.join(timeout=1)
        print("Шаг 3 · проверка завершена за %.1f с" % (time.monotonic() - started), flush=True)

    review_with_status()
else:
    print("Skipped. Resolve the environment check in step 2 first.")
'''

RUN = '''
if globals().get("STARTUP", {}).get("Сбой проверки"):
    print("Пропущено. Причина остановки сохранена в шаге 6. После исправления повторите шаг 3.")
elif globals().get("client") is not None and globals().get("INSTALL_VERIFIED"):
    client.run_or_reopen(globals())
else:
    print("Skipped. Resolve the environment check in step 2 first.")
'''

RESULTS = '''
if globals().get("STARTUP", {}).get("Сбой проверки"):
    print("Пропущено. Причина остановки сохранена в шаге 6. После исправления повторите шаг 3.")
elif globals().get("client") is not None and globals().get("INSTALL_VERIFIED"):
    client.present(globals())
else:
    print("Skipped. Resolve the environment check in step 2 first.")
'''


DIAGNOSTIC_TITLE = "## 6. Диагностика (по желанию)\n\nВыполните после остановки на любом шаге в том же ядре. Для библиотек показаны проверенные версии, ограничения и причины отказа. Заблокированные проверки зависят от другой библиотеки. Уровень 1 обозначает папку файла. HOME отмечен отдельно. Здесь выводятся сохранённые результаты проверки без путей и значений настроек. Файлы повторно не читаются, соединения не открываются."

DIAGNOSTICS = '''
def show_diagnostics():
    import sys
    report = globals().get("STARTUP")
    if not report:
        print("Python", sys.version.split()[0], "· выполните ячейки 1 и 2.")
        return
    first = ("Этап", "Готовность", "Блокирующих нарушений", report.get("Этап"),
             "Ошибок библиотек", "Проверка пакетов")
    actions = [key for key in report if key.startswith("Действие ")]
    rest = sorted(report, key=lambda key: report[key] == "не проверено")
    for check in dict.fromkeys((*first, *actions, *rest)):
        if check in report:
            lines = str(report[check]).splitlines() or [""]
            print(f"{check:22}  {lines[0]}")
            for line in lines[1:]:
                print(" " * 24 + line)


show_diagnostics()
'''


def _source_setup(task, revision):
    return START.replace("@TASK@", repr(task)).replace("@PIN@", repr(revision))


_TRIAL_SELECTION = {
    'cbr_originals': "OPTIONS.update(source_ids=(\"cbr.funding.dep_corp\",))",
    'escrow_history': "OPTIONS.update(issues=(\"2026-06-01\",))",
    'industry_apk': "OPTIONS.update(issues={\"debt\": (\"2026-01-01\",), \"issuance\": (\"2026-08-01\",)})",
    'banking_forms': "OPTIONS.update(form_codes=(\"101\",), date_from=\"2026-04-01\", date_to=\"2026-04-01\",\n               banks=((\"1481\", \"Сбербанк\"),))",
    'dbf_csv': "OPTIONS.update(form_codes=(\"101\",), dates_override=(\"2026-04-01\",))",
    'regional_mart': "PROFILE = \"ru-core-escrow\"\nNETWORK_TARGETS = (\"cbr.funding.funds_org\",)",
}
_TRIAL_GUIDE = {
    'cbr_originals': "Первый запуск запрашивает одну книгу Банка России (`cbr.funding.dep_corp`). Проверьте путь в `originals` и отчёт о загрузке. Для всех фиксированных адресов каталога отключите короткий режим. Для архива включите `DOWNLOAD_ZIP`.",
    'escrow_history': "Короткий режим выбирает публикацию на 1 июня 2026 года. Проверьте CSV в `records` и книгу в `wiki`. Хранение исходника задаёт `save_originals`, сохранение таблицы — `save_records`. Для сборки только из ранее сохранённых таблиц выберите `records_only=True` и укажите их даты.",
    'industry_apk': "Проверьте задолженность на 1 января и выдачи на 1 августа 2026 года. Это два отдельных выпуска, у каждой серии свой календарь. Для расчёта по нужным датам отключите короткий режим и задайте `issues` по сериям.",
    'dbf_csv': "Короткий режим выбирает форму 101 на 1 апреля 2026 года. Проверьте CSV, описание полей и отчёт. Для сжатых RAR нужен доступный распаковщик. Можно использовать ZIP или DBF из папки, показанной на шаге 3.",
    'banking_forms': "Короткий режим выбирает банк № 1481 и форму 101 на 1 апреля 2026 года. Сверьте выпуск и банк в итоговой книге. Для сжатых RAR нужен доступный распаковщик. Локальные ZIP и DBF можно положить в папку, показанную на шаге 3.",
    'regional_mart': "Для первой проверки выбран профиль `ru-core-escrow`. Из сети запрашивается только `cbr.funding.funds_org`. Ожидается частичная витрина. Проверьте покрытие перед использованием книг. Для общего профиля отключите короткий режим. Дополнительные источники определяет `NETWORK`.",
    'frank_rg': "В Colab выполните шаги 1–3. Выберите семейство отчётов, создайте указанную папку, если она отсутствует, и положите туда файлы. Повторите шаг 3 и продолжайте с шага 4. Для проверки используйте только разрешённые для Colab документы. Автоматической загрузки отчётов из сети нет.",
    'kep2': "В Colab выполните шаги 1–3. Поместите книгу в показанную папку, например `2026-09.xlsx`. Повторите шаг 3 и продолжайте с шага 4. Для имени `KEP2.xlsx` сначала укажите месяц в `issue`.",
}
_TRIAL_INTRO = "**Первый запуск** · Используйте отдельную сессию Python 3.11+. В Colab начните с онлайн-запуска. Для расчёта в Jupyter сначала проверьте план, затем задайте `PREFLIGHT_ONLY = False` на шаге 1 и выполните всё заново. Политика среды сохраняет приоритет."
_TRIAL_NOTE = "В Colab короткий режим включён по умолчанию. Переключите `QUICK_TEST = False`, чтобы использовать основную выборку в настройках."


def _trial_cells(sources, task):
    """Keep the normal selection editable and override only its bounds for trials."""
    cells = list(sources)
    title, settings = cells[0][1].rstrip(), cells[2][1].rstrip()
    title += '\n\n' + _TRIAL_INTRO + '\n\n' + _TRIAL_GUIDE[task]
    if task in _TRIAL_SELECTION:
        title += '\n\n' + _TRIAL_NOTE
        settings += '\n\nQUICK_TEST = IN_COLAB  # False — основная выборка выше.\nif QUICK_TEST:\n'
        settings += textwrap.indent(_TRIAL_SELECTION[task], '    ')
        settings += '\n    print("Короткая проверка · QUICK_TEST = True", flush=True)'
    settings += '''

print("Задача", TASK, "· версия шаблона", REVISION[:12],
      "·", "проверка" if PREFLIGHT_ONLY else "выполнение", flush=True)
'''
    cells[0] = ('markdown', title)
    cells[2] = ('code', settings)
    return tuple(cells)


def _regional_sources(revision, *, preview=''):
    return (
        ('markdown', '# Regional mart\n\nOne root, 103 territory rows and three Excel books under '
         '`wiki/regional-mart`. All calendars start at 31 December 2019. Flows cover the entire month, quarter or year. '
         'Stocks use closing dates. Missing components leave a blank. The last 30 sheets cover SMEs. '
         'The standard profiles exclude mortgage breakdowns and bank offices.'),
        ('markdown', "## 1. Настройки\n\nВыберите параметры задачи. Среда задаёт расположение данных. Для предварительного просмотра включите `PREFLIGHT_ONLY`. После изменения настроек повторите проверку рабочей области. Передавайте только чистые копии блокнотов."),
        ('code', REGIONAL_SETTINGS.format(task='regional_mart', revision=revision, preview=preview, parallelism=_parallelism('regional_mart'),
                                         **SPECS['regional_mart'].defaults)),
        ('markdown', CHECK),
        ('code', _source_setup("regional_mart", revision)),
        ('markdown', "## 3. Исходные данные\n\nПроверьте папки оригиналов и даты. В Jupyter используются файлы с общего диска и ранее опубликованные наборы. В Colab можно задать каталог с архивными CSV в `ARCHIVE_FOLDER`. Для проверки состава данных выберите `PREFLIGHT_ONLY = True`."),
        ('code', WORKSPACE),
        ('markdown', '## 4. Build and list the three workbooks\n\nThe default macro profile includes '
         'project finance and comparable industrial indices in monthly and annual books. '
         'A partial edition has its own folder, displays usable values and '
         'reports missing inputs. Read the index in each workbook before using the data.'),
        ('code', RUN),
        ('markdown', '## 5. Optional offline replay\n\nSet `REPLAY = True` before reviewing a new calculation. '
         'Replay uses the local snapshot. This cell only closes the workspace. '
         'To reopen saved output in a new session, set `OPEN_RUN_ID` in Settings.'),
        ('code', RESULTS),
    )


def _cell(kind, source, identifier):
    source = textwrap.dedent(source).strip() + '\n'
    if kind == 'code':
        compile(source, identifier, 'exec')
    cell = {'cell_type': kind, 'id': identifier, 'metadata': {}, 'source': source.splitlines(True)}
    if kind == 'code':
        cell.update(execution_count=None, outputs=[])
    return cell


def _write_notebook(path, task, revision, sources):
    (_, introduction), *steps = sources
    sources = (('markdown', f'{introduction}\n\n{NOTICE}'), *steps,
               ('markdown', DIAGNOSTIC_TITLE), ('code', DIAGNOSTICS))
    notebook = {
        'nbformat': 4, 'nbformat_minor': 5,
        'metadata': {
            'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'},
            'language_info': {'name': 'python'}, 'colab': {'provenance': []},
            'stratbox': {'task': task, 'revision': revision, 'default_parallelism': _parallelism(task)},
        },
        'cells': [_cell(kind, source, f'{task}-{index:02}')
                  for index, (kind, source) in enumerate(sources, start=1)],
    }
    path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return path


def build(output, *, revision, archive=None, trial=False):
    """Write portable notebook JSON, with no executed output or mutable pin."""
    if type(trial) is not bool:
        raise TypeError("Select the trial variant with a boolean.")
    if re.fullmatch(r'[0-9a-f]{40}', revision) is None:
        raise ValueError('Supply the complete lowercase 40-character source commit.')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    if set(SPECS) != set(TASKS) | {'regional_mart'}:
        raise ValueError('Analytical client set differs from the installed task catalog.')
    preview = 'not IN_COLAB or ' if trial else ''
    paths = []
    for task, (filename, title, extras, rar, description, options) in TASKS.items():
        options = textwrap.indent(textwrap.dedent(options).strip(), '    ')
        sources = (
            ('markdown', f'# {title}\n\n{description}'),
            ('markdown', "## 1. Настройки\n\nВыберите параметры задачи. Среда задаёт расположение данных. Для предварительного просмотра включите `PREFLIGHT_ONLY`. После изменения настроек повторите проверку рабочей области. Передавайте только чистые копии блокнотов."),
            ('code', SETTINGS.format(task=task, revision=revision, options=options, preview=preview,
                                    parallelism=_parallelism(task))),
            ('markdown', CHECK),
            ('code', _source_setup(task, revision)),
            ('markdown', '## 3. Workspace'),
            ('code', WORKSPACE),
            ('markdown', '## 4. Run or reopen'),
            ('code', RUN),
            ('markdown', '## 5. Results'),
            ('code', RESULTS),
        )
        if trial:
            sources = _trial_cells(sources, task)
        paths.append(_write_notebook(output / filename, task, revision, sources))
    regional = _regional_sources(revision, preview=preview)
    if trial:
        regional = _trial_cells(regional, 'regional_mart')
    paths.append(_write_notebook(output / REGIONAL_FILENAME, 'regional_mart', revision, regional))
    readme = output / 'README.md'
    trial_intro = '''## First run in the trial set

These eight notebooks use the same SDK as the regular clients. In a separate hosted Colab runtime per task, choose **Run all** for a small online selection. Start with **CBR File Archiver**. For Frank RG and KEP2, run steps 1–3, supply the local files, repeat step 3 and continue. Access to the publisher and the packages for that task are required. On an empty runtime the public source download requires online mode. If the check reports a missing library, follow the suggested command in a separate Colab cell and restart. No cell installs software.

Set `QUICK_TEST = False` to use the main selection above the switch. Regional Mart requests one source first and produces a partial edition when available. Jupyter starts in preview mode. Set `PREFLIGHT_ONLY = False` and rerun after checking the data root, input files and selection. Host restrictions always apply. For a disconnected kernel use the trusted local checkout and local data, with `NETWORK` and `RUN_MODE` both set to `"offline"`.

If step 3 stops, run step 6 in the same live kernel. It reads the saved diagnosis only. A catalog failure precedes all statistical processing. After a kernel restart the online bootstrap retrieves a fresh pinned copy when the previous session marker is lost. For offline use, supply a trusted local checkout in Jupyter. To use local reporting forms, set `NETWORK = RUN_MODE = "offline"` and `REUSE = "missing"` and repeat workspace review. A verified technical pair can replace the source archive. A compressed RAR still needs a compatible reader if it is the only allowed input.

Track execution, coverage, publication and verified delivery separately. An offered browser download has no receipt. Keep the run ID for reopening and preserve executed notebooks separately from the clean release.

To regenerate this set, use the notebook builder with `--trial` and the target revision above. The default release build retains its standard selection.

''' if trial else ''
    readme.write_text(
        f'# Stratbox analytical notebooks\n\n{NOTICE}\n\n'
        f'Target core revision: `{revision}`.\n\n{trial_intro}'
        f'## [Regional mart]({REGIONAL_FILENAME})\n\n'
        "Open a clean notebook in Python 3.11+ with the required libraries available. In Jupyter use a trusted Git source configured by the host. The environment supplies the data space. Choose Run All. Use one session per task. Hosted Colab can fetch the pinned public sources on a fresh online run. "
        'Use `NETWORK="cbr"` for Bank of Russia access, `"offline"` for local data only '
        'or `"registered"` for all supported publishers. '
        'In Colab set `ARCHIVE_FOLDER` to an optional Tabularium checkout or a folder of historical CSVs. '
        'Use `NETWORK_TARGETS` to retry named sources while keeping all eligible local inputs. '
        'Set `COVERAGE_ZIP = True` for a verified three-book ZIP with coverage.json. '
        'Use `PREFLIGHT_ONLY` to review the plan without importing those files. Monthly, quarterly and annual '
        'books share a snapshot. Flows require complete periods. The final sheets cover SMEs. '
        'Set `REPLAY = True` before review to reproduce the snapshot locally during execution.\n\n'
        '## Source and calculation notebooks\n\n'
        'Open one notebook in Google Colab or local Jupyter, adjust Settings, and run the cells in order. '
        '`MAX_PARALLEL` defaults to 4, or 12 for the original workbook archiver. '
        'Reduce it on a constrained host. A preflight summary precedes execution. Step 6 displays the saved permission checks, package versions, active constraints and startup and publication status. Resolve the reported failures first. After changing packages restart the kernel and repeat steps 1–3. Shared Jupyter treats HOME and its ancestors as host infrastructure only for the personal ~/keys/stratbox.env route without a managed policy. Protect the file with mode 0600. Run it in the same kernel. It opens no files or connections. '
        'The notebook reports HTTP 403 responses separately from local skips. '
        'After repeated denials, check access before retrying or provide local data. '
        'Colab raises on failed runs after diagnostics. Partial deliveries remain available. '
        'Hosted Colab uses /content. For an unmanaged shared original, preview with `MANUAL_INPUTS = {"originals/.../file.xlsx": None}` then approve the printed size and digest as a tuple before running. Only select trusted inputs. '
        'Set `PREFLIGHT_ONLY = True` to skip processing and downloads. '
        'For source clients, `DISCOVER = True` allows publisher index requests during preflight. '
        '`REUSE = "missing"` fills gaps. Choose `"validate"` to check current publisher data. '
        '`FILE_PREVIEW_LIMIT` limits displayed paths without changing delivery or download selection. '
        '`EXTRACTED_NAMING = "dated"` distinguishes repeated extracted DBF filenames across dates. '
        '`SHOW_PROGRESS` enables live progress. `PROGRESS_DETAIL` accepts `compact`, `standard` or '
        '`detailed`. `PROGRESS_POLL_SECONDS` controls the display refresh interval.\n\n'
        '| Task | Notebook | Required inputs | Products | Mode details |\n'
        '| --- | --- | --- | --- | --- |\n' +
        ''.join(f'| `{task}` | [{values[0]}]({values[0]}) | ' + ' | '.join(TASK_GUIDE[task]) + ' |\n'
                for task, values in TASKS.items()) +
        '\n`update` follows the selected reuse policy. `refresh` requests originals again. '
        '`offline` and `rebuild` use explicit or retained originals without network access. '
        'A compressed RAR requires an external extractor. The banking notebooks test that capability '
        'and allow ZIP and direct DBF inputs when it is unavailable. '
        'The DBF client keeps verified CSV pairs across access gaps by default. '
        'Use `allow_partial=False` for closed, complete coverage. Keep `strict=True` to block invalid conversions. '
        'Use ISO dates for date filters. Discovery can leave the coverage denominator unknown.\n\n'
        'Set `OPEN_RUN_ID = None` for a new run, or enter a saved Run ID in Settings to reopen it. '
        'Opening uses the original task and data root. Results shows execution, coverage and delivery '
        'independently, with measured work and currently verified files. Use the displayed paths for '
        'manual download if a browser transfer fails.\n\n'
        'Opening verifies a saved run without publishing it or starting a replay. '
        'To publish a saved run, set `RESUME_PUBLICATION = True` with its exact `OPEN_RUN_ID` and review the workspace again. '
        'The shared location must allow publication. '
        '`PREFLIGHT_ONLY = True` skips publication and downloads. '
        'Reset both run settings before starting a new calculation.\n\n'
        '## One data root and optional downloads\n\n'
        'Shared Jupyter sessions require a host binding. A separate export grant (`STRATBOX_EXPORT=1` in the kernel environment) enables ZIP export of a verified run. Folder selection is limited to local sessions. Working copies and journals are private to the user and task. Check publication status, Run ID and `PUBLISHED_PATHS` before closing. A preview or a local calculation alone does not confirm delivery. Keep addresses out of distributed notebooks.\n\n'
        'Colab uses `/content`. Jupyter publishes into the selected shared folder. '
        'Workspace previews source folders under `originals/`. For a manual delivery, create the required '
        'folder if absent and put files directly inside it. In shared sessions explicitly review and approve each original. Online deliveries create their '
        'own folders and keep publisher filenames by default.\n\n'
        '`ORIGINAL_NAMING="original"` keeps the supplied name. For dated publications, choose '
        '`year`, `month` or `day` for `YYYY`, `YYYY-MM` or `YYYY-MM-DD`. '
        'The `prefix-year`, `prefix-month` and `prefix-day` presets use a source-specific prefix. '
        'For example, `ORIGINAL_NAMING="prefix-month"` and `ORIGINAL_PREFIX="escrow"` '
        'publish `escrow-2022-07.xlsx`. Choose a precision that separates issues and use '
        'the default source-specific prefix when several series share one folder. '
        'Date presets require a publication date of the requested precision. '
        'For a per-source choice, set `ORIGINAL_NAMING = {"cbr.project_finance.escrow": "month"}`. '
        'Other sources keep their names. '
        'Manual uploads stay in place.\n\n'
        'The task routes publisher bytes to `originals/`, DBF pairs to the technical artifact store, '
        'source-specific tables to `records/` and finished products to `wiki/`. '
        'Escrow records use `records/russia/authorities/cbr/project-finance/YYYY/YYYY-MM-DD.csv` '
        'regardless of the workbook naming preset. The `_registry/` folder '
        'holds registries. The `universe/` folder is for the integrated database. Colab storage is temporary.\n\n'
        'Set `DOWNLOAD_ZIP` to package the saved selection. For a folder, set `ZIP_FOLDER` to its relative '
        'path. Use `ZIP_MEMBER_IDS` for a subset of the full relative paths in that folder. '
        'Use `KEEP_OPEN=True` to inspect `workspace.folder(ZIP_FOLDER).members` interactively. '
        'After the transfer finishes, call `download_session.close()`. Use `close_workspace()` '
        'after an interactive run. The default releases the root automatically.\n\n'
        '## Save and reopen a Colab run in another session\n\n'
        '1. Wait for tasks and downloads to finish. Close any interactive workspace. '
        'Record the task, run ID, core revision and approved data location.\n'
        '2. Save the complete closed data root including hidden state and registries to durable storage '
        'outside the space. Verify file checksums. A product download alone cannot restore the run.\n'
        '3. Restore the complete root in a fresh session and bind its location through the host. '
        'Use the matching source tree, set `OPEN_RUN_ID` and run the cells in order. '
        'Compare the ID and the checksums of the verified products.\n', encoding='utf-8')

    if archive is not None:
        archive = Path(archive)
        archive.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(archive, 'w', compression=ZIP_DEFLATED) as bundle:
            for path in sorted(paths):
                entry = ZipInfo('notebooks/' + path.name, date_time=(1980, 1, 1, 0, 0, 0))
                entry.compress_type = ZIP_DEFLATED
                entry.create_system = 3
                entry.external_attr = 0o644 << 16
                bundle.writestr(entry, path.read_bytes())
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--trial', action='store_true', help='Small Colab selections and Jupyter preview by default.')
    arguments = parser.parse_args()
    paths = build(arguments.output, revision=arguments.revision, archive=arguments.archive, trial=arguments.trial)
    print(json.dumps({'files': len(paths), 'revision': arguments.revision,
                      'output': str(arguments.output), 'archive': str(arguments.archive)}))


if __name__ == '__main__':
    main()

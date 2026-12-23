"""One admission and lifecycle for portable analytical clients."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, distribution
from os import environ
from pathlib import Path
from threading import Lock
import json
import sys

import stratbox
from stratbox.core.runtime import HostPolicy
from stratbox.core.runtime.dependencies import MissingExtra, require_extra
from stratbox.shared.build import implementation_identity
from stratbox.sdk.launch_settings import LaunchError
from stratbox.sdk.binding import ObjectGrant, RootRequest
from stratbox.sdk.notebook_output import clear_transfer, present_result
from stratbox.sdk.notebook_diagnostics import catalog_failure, clear_outcome, record_requirements
from stratbox.sdk.notebook_requirements import DependencyCheck, inspect_task
from stratbox.sdk.notebook_tasks import (
    open_workspace, publication_request, replay_regional, review_regional, run_regional, run_task,
)
from stratbox.sdk.space import HostRoot, SharedRoot

CLIENT_INTERFACE = 1
_LOADED_BUILD = None


def _installed_build(revision, provisioned, sources=None):
    global _LOADED_BUILD
    origin = Path(stratbox.__file__).resolve()
    from stratbox.sdk.notebook_requirements import source_project
    project = source_project()
    if project is not None:
        if origin != project.parent / "src/stratbox/__init__.py":
            raise RuntimeError("The selected source and imported code differ. Restart this kernel.")
        dist = None
    else:
        try:
            dist = distribution("stratbox")
        except PackageNotFoundError:
            raise RuntimeError("No matching Stratbox source or installed distribution.") from None
        expected = Path(dist.locate_file("stratbox/__init__.py")).resolve()
        require_extra("packaging", "notebooks", distribution_name="packaging")
        from packaging.version import Version
        if origin != expected or Version(stratbox.__version__) != Version(dist.version):
            raise RuntimeError("Stratbox import and distribution disagree. Restart this kernel.")
    provenance = {}
    if dist is not None:
        try:
            provenance = json.loads(dist.read_text("direct_url.json") or "{}")
        except (ValueError, OSError):
            raise RuntimeError("Unreadable distribution origin. Repair the kernel installation.") from None
    if not isinstance(provenance, dict):
        raise RuntimeError("Invalid Stratbox origin metadata.")
    vcs = provenance.get("vcs_info") or {}
    pinned = (provenance.get("url") == "https://github.com/ForestTiger-GH/stratbox.git"
              and vcs.get("vcs") == "git" and vcs.get("commit_id") == revision)
    if provisioned and not pinned:
        raise RuntimeError("Hosted installation differs from the requested source. Start a clean runtime.")
    identity = implementation_identity()
    selected = origin, identity, sources
    if _LOADED_BUILD is not None and _LOADED_BUILD != selected:
        raise RuntimeError("Версия исходников изменилась. Перезапустите ядро и выполните всё.")
    if environ.get("STRATBOX_APPROVED_BUILD", identity) != identity:
        raise RuntimeError("This kernel does not contain its approved Stratbox build.")
    info = dict(package_version=stratbox.__version__, python_version=sys.version.split()[0],
                build_identity=identity, installation="source" if project is not None else "installed",
                revision_verified=pinned, source_revision=revision if pinned else None)
    if sources is not None:
        if project is None or project.parent != sources.project or provisioned:
            raise RuntimeError("Проверьте выбранные исходники Stratbox.")
        info.update(installation="git", source_commits=sources.commits,
                    revision_verified=True, source_revision=sources.core)
    _LOADED_BUILD = selected
    return info


_LOCATION_RESOLVER: Callable[[RootRequest], SharedRoot | HostRoot | ObjectGrant] | None = None
_RESOLVER_LOCK = Lock()


def install_location_resolver(resolve: Callable[[RootRequest], SharedRoot | HostRoot | ObjectGrant]) -> None:
    """Bind the host's directory selector once, before starting this kernel.

    The host owns coordinates, identity and authorization. A fresh kernel
    is required to change the binding.
    """
    if not callable(resolve):
        raise TypeError("The host directory resolver must be callable.")
    global _LOCATION_RESOLVER
    with _RESOLVER_LOCK:
        if _LOCATION_RESOLVER is not None and _LOCATION_RESOLVER is not resolve:
            raise RuntimeError("A directory resolver is already installed. Restart the kernel to change it.")
        _LOCATION_RESOLVER = resolve


def _location(state, cache=None):
    required = state.get("REQUIRE_SHARED", False)
    resolve = _LOCATION_RESOLVER
    if required and resolve is None:
        raise RuntimeError("A shared location provider is required.")
    if resolve is not None:
        run_id, resume = publication_request(state)
        action = ("preview" if state.get("PREFLIGHT_ONLY") else "resume" if resume
                  else "open" if run_id else "run")
        request = RootRequest(state.get("TASK", ""), action, run_id)
        if cache is not None and request in cache:
            return cache[request]
        location = resolve(request)
        if isinstance(location, ObjectGrant):
            raise PermissionError("binding.directory_required")
        if not isinstance(location, (SharedRoot, HostRoot)):
            raise TypeError("The host must supply a SharedRoot or HostRoot.")
        if required and not isinstance(location, SharedRoot):
            raise RuntimeError("A shared directory is required.")
        if isinstance(location, SharedRoot) and request.task and cache is not None:
            location = location.for_task(request.task, require_primary=True)
        if cache is not None:
            cache.clear()
            cache[request] = location
        return location
    if state.get("DATA_ROOT_RESOLVER") is not None or state.get("DATA_ROOT_OPTIONS"):
        raise RuntimeError("Untrusted location override.")
    if state.get("HOST_DIRECTORY") and not state.get("IN_COLAB") and not environ.get("STRATBOX_DATA_ROOT", "").strip():
        raise RuntimeError("The host must supply an existing data directory.")
    raw = state.get("DATA_ROOT")
    if not isinstance(raw, (str, Path)) or not str(raw).strip():
        raise ValueError("DATA_ROOT must be a local path.")
    if state.get("HOST_DIRECTORY") or state.get("IN_COLAB") and str(raw) == "/content":
        return HostRoot(Path(raw).expanduser())
    return Path(raw).expanduser().resolve()


@dataclass(frozen=True)
class NotebookRequest:
    """Immutable choices that affect resources, distinct from display controls."""

    task: str
    root: object
    network: str
    mode: str
    policy: str
    discovery: bool
    provider_identity: tuple
    reuse: str
    parallelism: int
    naming: tuple
    run_id: str | None
    resume_publication: bool

    @property
    def opening(self):
        return self.run_id is not None

    @classmethod
    def read(cls, state, cache):
        run_id, resume = publication_request(state)
        if environ.get("STRATBOX_PREVIEW_ONLY") == "1":
            state["PREFLIGHT_ONLY"] = True
        root = _location(state, cache)
        if resume and not isinstance(root, SharedRoot):
            raise ValueError("RESUME_PUBLICATION requires a shared directory.")
        adapters = state.get("PROVIDERS")
        roles = tuple(sorted((k, id(v)) for k, v in adapters.items())) if isinstance(adapters, Mapping) else ()
        return cls(state["TASK"], root,
                   state["NETWORK"], state["RUN_MODE"], state["HTTP_POLICY"],
                   state["PROVIDER_DISCOVERY"], (id(adapters), roles),
                   state["REUSE"], state["MAX_PARALLEL"],
                   tuple(repr(state.get(k)) for k in ("ORIGINAL_NAMING", "ORIGINAL_PREFIX", "EXTRACTED_NAMING")),
                   run_id, resume)


def _require_idle(state):
    handle = state.get("task_handle")
    if handle is not None and not handle.done():
        raise RuntimeError("The previous run is still closing. Wait for task_handle.result().")


def _reset(state):
    _require_idle(state)
    clear_transfer(state)
    state.update(result=None, task_handle=None, preflight=None, books=(), replay_books=(), run_id=None, PUBLICATION=None, PUBLISHED_PATHS=())


def _validate(state, request):
    if state.get("MANUAL_INPUTS") and (state.get("OPEN_RUN_ID") is not None
            or state["TASK"] == "regional_mart" or state["RUN_MODE"] == "rebuild"):
        raise ValueError("directory.manual_input_not_applicable")
    shared = isinstance(getattr(request, "root", None), SharedRoot)
    if shared and state.get("ARCHIVE_FOLDER") is not None:
        raise ValueError("В Jupyter оставьте ARCHIVE_FOLDER = None. Используется общая папка.")
    if shared and not state.get("PREFLIGHT_ONLY") and (
            state.get("DOWNLOAD_ZIP") or state.get("COVERAGE_ZIP") or state.get("AUTO_DOWNLOAD")):
        if environ.get("STRATBOX_EXPORT") != "1":
            raise PermissionError("binding.export_denied")
        if state.get("ZIP_FOLDER") is not None or state.get("ZIP_MEMBER_IDS") is not None:
            raise PermissionError("binding.selection_required")
    options = state.get("OPTIONS", {})
    local = (request.mode in {"offline", "rebuild"} or request.network == "offline"
             or request.policy == "disabled" or HostPolicy.from_environment().mode == "offline")
    checks = inspect_task(request.task, local=local, profile=state.get("PROFILE"),
                          options=options, reopen=request.opening)
    extras = tuple(dict.fromkeys(row.group for row in checks))
    state.setdefault("STARTUP", {})["Группа HTTP"] = "выбрана" if "http" in extras else "не требуется"
    return extras, record_requirements(state, checks)


def _environment():
    keys = ("STRATBOX_LAUNCH", "STRATBOX_STATE_DIRECTORY", "STRATBOX_HOST_POLICY", "STRATBOX_APPROVED_BUILD",
            "STRATBOX_PREVIEW_ONLY", "STRATBOX_DATA_ROOT", "STRATBOX_PROFILE_SHA256",
            "STRATBOX_GIT_CORE", "STRATBOX_GIT_HOST", "STRATBOX_HOME", "STRATBOX_SETTINGS_FILE",
            "STRATBOX_GIT_CORE_BRANCH", "STRATBOX_GIT_HOST_BRANCH", "STRATBOX_GIT_CORE_COMMIT",
            "STRATBOX_GIT_HOST_COMMIT", "STRATBOX_PROFILE", "STRATBOX_MANAGED_FORMAT", "STRATBOX_EXPORT")
    return (id(_LOCATION_RESOLVER), *(environ.get(key) for key in keys))


def _freeze(value):
    if isinstance(value, Mapping):
        return ("map", tuple(sorted((_freeze(k), _freeze(v)) for k, v in value.items())))
    if isinstance(value, (tuple, list)):
        return (type(value).__name__, tuple(_freeze(v) for v in value))
    if isinstance(value, Path):
        return ("path", str(value))
    if value is None or type(value) in (str, bool, int, float):
        return (type(value).__name__, value)
    raise TypeError("Unsupported notebook option type.")


def _selection(state):
    keys = ("PREFLIGHT_ONLY", "DISCOVER", "REPLAY", "DOWNLOAD_ZIP", "ZIP_FOLDER",
            "ZIP_MEMBER_IDS", "AUTO_DOWNLOAD", "COVERAGE_ZIP", "RESUME_PUBLICATION",
            "IN_COLAB", "HOST_DIRECTORY", "OPEN_RUN_ID")
    if state.get("OPEN_RUN_ID") is None:
        keys += ("OPTIONS", "PROFILE", "ARCHIVE_FOLDER", "ALLOW_PARTIAL", "NETWORK_TARGETS",
                 "AS_OF", "DATE_TO", "MANUAL_INPUTS")
    return tuple(_freeze(state.get(k)) for k in keys)


class NotebookClient:
    """Hold only attempt-specific state, leaving SDK planning and receipts authoritative."""

    def __init__(self, state, *, task, interface, revision, provisioned=False, _sources=None):
        if interface != CLIENT_INTERFACE or state["TASK"] != task:
            raise RuntimeError("Choose a supported notebook and kernel for this task.")
        self.task = task
        self.regional = task == "regional_mart"
        self.environment = _environment()
        self._source_guard = None
        self.phase = "checking"
        self.request = None
        self._requires_shared = bool(state.get("REQUIRE_SHARED"))
        self._lease = None
        self._locations = {}
        self._workspace = None
        _reset(state)
        self._sources = _sources
        startup = state.setdefault("STARTUP", {})
        state.update(INSTALL_VERIFIED=False, INSTALLATION={}, DEPENDENCY_CHECKS=())
        for key in ("Ошибок библиотек", "Проверка пакетов", "Группа HTTP"):
            startup.pop(key, None)
        try:
            if _sources is None:
                info = _installed_build(revision, provisioned)
            else:
                info = _installed_build(revision, provisioned, _sources)
        except MissingExtra as error:
            name = "stratbox" if error.module == "stratbox" else "packaging"
            record_requirements(state, (DependencyCheck("notebooks", name, name).failure(error),))
            raise
        startup.update({"Stratbox": info["package_version"], "Этап": "Пространство данных"})
        self.checked = NotebookRequest.read(state, self._locations)
        self._shared = isinstance(getattr(self.checked, "root", None), SharedRoot)
        guarded = self._shared and self.checked.root.check_state()
        startup["Рабочее состояние"] = "проверено" if guarded else "определяет среда"
        startup.update({"Пространство данных": "общее" if self._shared else "локальное", "Этап": "Библиотеки"})
        self.selection = _selection(state)
        self._pinned_host = self.checked.root if (isinstance(self.checked, NotebookRequest)
                                                   and isinstance(self.checked.root, HostRoot)) else None
        self._scope = getattr(getattr(self.checked, "root", None), "identity", None)
        info["extras"], info["versions"] = _validate(state, self.checked)
        info["host_policy"] = HostPolicy.from_environment().mode
        startup["Этап"] = "Готовность"
        state.update(INSTALLATION=info, WORKSPACE_READY=False, INSTALL_VERIFIED=True)
        self.phase = "ready"
        if _sources is not None:
            label = (f"ядро {_sources.core[:12]} · расширение {_sources.host[:12]}"
                     if _sources.host else f"единый проект {_sources.core[:12]}")
            package = sys.modules.get(_sources.package.name)
            release = getattr(package, "__version__", "")
            if isinstance(release, str) and release.count(".") == 2 and all(
                    part.isdecimal() and len(part) <= 8 for part in release.split(".")):
                info["host_version"] = release
                label += f" · версия расширения {release}"
            print(f"Stratbox {info['package_version']} · Python {info['python_version']} · Git · {label}")
        else:
            print(f"Stratbox {info['package_version']} ({info['installation']}) | Python {info['python_version']} | "
                  f"Host policy: {info['host_policy']} | {', '.join(info['extras'])}")

    def _check(self, state, *, reviewing=False):
        _require_idle(state)
        try:
            if self._source_guard is not None:
                self._source_guard()
            if self._sources is not None:
                self._sources.verify()
                self._sources.verify_binding()
                info = state.get("INSTALLATION")
                if (not isinstance(info, dict) or info.get("source_commits") != self._sources.commits
                        or info.get("source_revision") != self._sources.core
                        or info.get("revision_verified") is not True or info.get("installation") != "git"):
                    raise RuntimeError("Изменились сведения о версиях. Выполните блокнот заново.")
            if bool(state.get("REQUIRE_SHARED")) != self._requires_shared:
                raise RuntimeError("Изменилось назначение. Выполните блокнот заново.")
            if self.environment != _environment() or self.task != state["TASK"]:
                raise RuntimeError("The environment or task changed. Run all cells in the selected kernel again.")
            if not state.get("INSTALL_VERIFIED"):
                raise RuntimeError("Run the environment check before opening data.")
            if self._requires_shared and (state.get("PROVIDERS") is not None or not state.get("PROVIDER_DISCOVERY")
                                 or state.get("HTTP_POLICY") != "routed_only"):
                raise RuntimeError("Изменились условия доступа. Выполните блокнот заново.")
            if not reviewing and self.request is not None:
                if self.selection != _selection(state):
                    raise RuntimeError("Review the current selection and effects before continuing.")
                if state.get("WORKSPACE_READY") and not self.regional:
                    if state.get("workspace") is not self._workspace:
                        raise RuntimeError("Review the workspace again. The active data space changed.")
                    if isinstance(self.request.root, SharedRoot) and self._workspace.location is not self.request.root:
                        raise RuntimeError("Review the workspace again. The selected directory changed.")
            checked = NotebookRequest.read(state, self._locations)
            if (isinstance(getattr(checked, "root", None), SharedRoot) != self._shared
                    or self._shared and getattr(checked.root, "identity", None) != self._scope):
                raise RuntimeError("The host scope changed. Restart the kernel.")
            if self._shared:
                checked.root.check_state()
            if self._pinned_host is not None:
                self._pinned_host.revalidate()
                if checked.root != self._pinned_host:
                    raise RuntimeError("The bound directory changed. Restart the kernel.")
            if isinstance(checked, NotebookRequest) and isinstance(checked.root, SharedRoot) and not reviewing:
                self._access(state, checked.root, write=False)
            return checked
        except BaseException as exc:
            state.setdefault("STARTUP", {})["Готовность"] = "остановлено"
            if isinstance(exc, LaunchError):
                report = state.setdefault("STARTUP", {})
                stage = "Рабочее состояние" if exc.code.startswith("STATE_") else "Повторная проверка"
                report.update(exc.checks)
                report.update({"Этап": stage, stage: str(exc), "Готовность": "остановлено"})
            self.phase = "failed"
            self.close(state)
            _reset(state)
            raise

    def close(self, state, *, transfers=True):
        _require_idle(state)
        try:
            if self._workspace is not None:
                self._workspace.close()
            if transfers:
                clear_transfer(state)
        finally:
            self._workspace = None
            state["WORKSPACE_READY"] = False
            if self._lease is not None:
                lease, self._lease = self._lease, None
                lease.__exit__(None, None, None)

    def _sending(self, state):
        return (self._shared and not state["PREFLIGHT_ONLY"] and
                (not self.request.opening or self.request.resume_publication))

    def _access(self, state, root, *, write):
        report = state["STARTUP"]
        key = "Право публикации" if write else "Чтение"
        report["Этап"] = key
        try:
            root.check_access(write=write)
        except LaunchError as exc:
            report[key] = str(exc)
            raise
        except Exception as exc:
            if isinstance(exc, PermissionError):
                if write:
                    message = "STORAGE_WRITE_DENIED · Проверьте права на создание файлов и профиль записи."
                else:
                    message = "STORAGE_READ_DENIED · Проверьте права на чтение каталога."
            elif isinstance(exc, FileNotFoundError):
                message = "STORAGE_ROOT_INVALID · Проверьте существование корня данных."
            elif isinstance(exc, (ImportError, AttributeError)):
                message = "RUNTIME_DEPENDENCY_MISSING · Проверьте библиотеки доступа в ядре Python."
            else:
                message = "STORAGE_CONNECTION_FAILED · Проверьте подключение и доступность каталога."
            report[key] = message
            if isinstance(exc, PermissionError):
                raise PermissionError(message) from None
            raise RuntimeError(message) from None

    def _check_directory(self, state):
        root = self.request.root
        report = state["STARTUP"]
        if isinstance(root, SharedRoot):
            self._access(state, root, write=False)
            report["Чтение"] = "корень доступен, интерфейс чтения проверен"
            report["Этап"] = "Право публикации"
            write = self._sending(state)
            if write:
                from stratbox.sdk.analytical.catalog import TASKS
                required = TASKS[self.task].output
                if root.publication == "never" or required not in root.roles:
                    message = ("STORAGE_WRITE_DENIED · Профиль запрещает выпуск в " + required
                               + ". Для просмотра задайте PREFLIGHT_ONLY = True или согласуйте профиль записи.")
                elif not self.request.opening and root.publication != "auto":
                    message = "STORAGE_PUBLICATION_UNSUPPORTED · Для нового запуска нужен профиль автопубликации."
                else:
                    message = None
                if message:
                    report["Право публикации"] = message
                    raise PermissionError(message)
                self._access(state, root, write=True)
            report["Право публикации"] = ("разрешено профилем, без пробной записи" if write else "запись не запрошена")
            print("Общая папка доступна.", report["Право публикации"])
        elif self._requires_shared:
            raise RuntimeError("Запуск требует общей папки.")
        else:
            report["Право публикации"] = "локальный режим"

    def review(self, state):
        report = state["STARTUP"]
        _require_idle(state)
        clear_outcome(report)
        for key in ("Повторная проверка", "Блокировка", "План", "Каталог", "Сбой проверки", "Закрытие"):
            report.pop(key, None)
        report.update({"Этап": "Проверка", "Готовность": "проверка не завершена",
                       "Чтение": "не проверено", "Право публикации": "не проверено", "Публикация": "не запрошена"})
        try:
            requested = self._check(state, reviewing=True)
            self.close(state)
            _reset(state)
            self.phase = "checking"
            self.request = requested
            if self.request != self.checked or self.selection != _selection(state):
                report["Этап"] = "Библиотеки"
                extras, versions = _validate(state, self.request)
                state["INSTALLATION"].update(extras=extras, versions=versions)
                self.selection = _selection(state)
                self.checked = self.request
            if not (self.regional and self.request.opening):
                report["Этап"] = "Каталог"
                from stratbox.actions.catalog import catalog_snapshot
                catalog_snapshot()  # Shared cached snapshot used by DataSpace.open.
                report["Каталог"] = "готов"
            report["Этап"] = "Рабочая область"
            if isinstance(self.request.root, Path):
                state["DATA_ROOT"] = self.request.root
            if isinstance(self.request.root, SharedRoot):
                report["Этап"] = "Блокировка"
                lease = self.request.root.acquire_task()
                lease.__enter__()
                self._lease = lease
                report["Блокировка"] = "получена для проверки"
            self._check_directory(state)
            report["Этап"] = "План"
            if self.regional:
                review_regional(state, root=self.request.root)
            else:
                state["workspace"] = None
                try:
                    open_workspace(state, root=self.request.root)
                finally:
                    self._workspace = state.get("workspace")
        except BaseException as exc:
            self.phase = "failed"
            report["Готовность"] = "остановлено"
            report["Сбой проверки"] = report["Этап"]
            if report["Этап"] == "Каталог":
                report["Каталог"] = catalog_failure(exc)
                print("Каталог ·", report["Каталог"], flush=True)
            try:
                self.close(state)
            except Exception:
                report["Закрытие"] = "Проверьте освобождение рабочей области."
            state["workspace"] = None
            try:
                _reset(state)
            except Exception:
                report["Закрытие"] = "Проверьте освобождение рабочей области."
            if report["Этап"] == "Каталог":
                raise
            if isinstance(exc, LaunchError):
                if exc.code.startswith("STATE_"):
                    report["Этап"] = "Рабочее состояние"
                report.update(exc.checks)
                report["Сбой проверки"] = report["Этап"]
                report[report["Этап"]] = str(exc)
            elif self._shared and isinstance(exc, OSError) and report["Этап"] not in ("Чтение", "Право публикации"):
                message = "STORAGE_ACCESS_FAILED · Проверьте рабочий каталог и доступ к данным."
                report[report["Этап"]] = message
                raise RuntimeError(message) from None
            raise
        report["План"] = "готов"
        if not self._shared:
            report["Чтение"] = "пространство открыто"
        report.update({"Этап": "Готовность", "Готовность": "проверка пройдена"})
        if self._sending(state):
            report["Публикация"] = "ожидает выполнения"
        state["WORKSPACE_READY"] = True
        self.phase = "reviewed"

    def run_or_reopen(self, state):
        startup = state["STARTUP"]
        startup["Готовность"] = "повторная проверка"
        requested = self._check(state)
        _reset(state)
        clear_outcome(startup)
        if (not state["WORKSPACE_READY"] or requested != self.request
                or self.phase not in {"reviewed", "completed", "presented"}
                or (self._shared and self.phase != "reviewed")):
            self.close(state)
            self.phase = "failed"
            startup["Готовность"] = "повторите проверку 3"
            raise RuntimeError("Review the current settings in Workspace before starting the task.")
        self.phase = "running"
        previous_report = getattr(self.request.root, "last", None)
        try:
            if self._sending(state):
                if _selection(state) != self.selection:
                    raise RuntimeError("Изменились параметры отбора. Повторите проверку папки.")
                self._check_directory(state)
            startup.update({"Этап": "Выполнение", "Готовность": "проверка пройдена"})
            if self.regional:
                run_regional(state, root=self.request.root)
            else:
                run_task(state)
            state["run_id"] = getattr(state.get("result"), "run_id", None)
            if state["PREFLIGHT_ONLY"] and state["result"] is None:
                self.close(state)
                self.phase = "previewed"
                startup["Этап"] = "Просмотр"
            else:
                report = getattr(self.request.root, "last", None)
                if (report is not None and report is not previous_report
                        and report.run_id == getattr(state.get("result"), "run_id", None)):
                    state["PUBLICATION"] = report
                    print("Directory:", report.status, "·", report.confirmed, "/", report.total,
                          "· written", report.written, "· matched", report.matched,
                          "· versioned", report.versions, flush=True)
                    if report.status == "skipped":
                        print("Publication skipped:", report.details.get("code", "policy"), flush=True)
                if self._sending(state):
                    result = state.get("result")
                    state["run_id"] = getattr(result, "run_id", None)
                    if getattr(result, "outcome", None) in {"failed", "cancelled", "unknown"}:
                        startup["Публикация"] = "отменена · расчёт не завершён"
                        print("Расчёт не завершён. Публикация отменена. RUN_ID", state["run_id"])
                        if not self.regional:
                            present_result(state)
                        raise RuntimeError(f"Расчёт {result.outcome}. RUN_ID {state['run_id']}")
                    delivered = state.get("PUBLICATION")
                    if delivered and delivered.status == "partial":
                        state["PUBLISHED_PATHS"] = tuple(self.request.root.published_paths)
                        print("Частичная отправка. Подтверждены отдельные файлы, выпуск неполный.",
                              "RUN_ID", state["run_id"])
                    if (not delivered or delivered.status != "confirmed" or not delivered.total
                            or delivered.confirmed != delivered.total):
                        print("RUN_ID", state["run_id"], "·", getattr(result, "outcome", "unknown"))
                        startup["Публикация"] = ("PUBLICATION_UNCONFIRMED · Подтверждена только часть файлов. Проверьте RUN_ID."
                                                 if delivered and delivered.status == "partial" else
                                                 "PUBLICATION_UNCONFIRMED · Проверьте отчёт и RUN_ID.")
                        raise RuntimeError(startup["Публикация"])
                    paths = tuple(self.request.root.published_paths)
                    from stratbox.sdk.analytical.catalog import TASKS
                    state["PUBLISHED_PATHS"] = paths
                    role = TASKS[self.task].output
                    if (not delivered.details.get("release") or not delivered.details.get("primaries")
                            or not all(p.startswith(role + "/") and p in paths
                                       for p in delivered.details["primaries"])):
                        startup["Публикация"] = f"PUBLICATION_UNCONFIRMED · Проверьте {role} и RUN_ID."
                        raise RuntimeError(startup["Публикация"])
                    startup["Публикация"] = "выпуск подтверждён"
                    print("Выпуск опубликован на общем диске. RUN_ID", state["run_id"])
                    for name in paths[:state.get("FILE_PREVIEW_LIMIT") or len(paths)]:
                        print("  ", name)
                    if len(paths) > (state.get("FILE_PREVIEW_LIMIT") or len(paths)):
                        print("Полный список путей на диске — PUBLISHED_PATHS.")
                if self.regional and state.get("REPLAY") and not self.request.opening:
                    replay_regional(state, root=self.request.root)
                self.phase = "completed"
                startup["Этап"] = "Результаты"
        except BaseException as error:
            startup["Готовность"] = "выполнение остановлено"
            report = getattr(error, "report", None)
            if report is not None or startup.get("Публикация") == "ожидает выполнения":
                startup["Публикация"] = "PUBLICATION_UNCONFIRMED · Проверьте журнал и RUN_ID."
            if report is not None:
                state["run_id"] = report.run_id
                state["PUBLICATION"] = report
                print("Directory:", report.status, "· confirmed", report.confirmed, "/", report.total,
                      "· step", report.step, "· file", report.ordinal, "· uncertain", report.uncertain,
                      "· not started", report.pending, "· run", report.run_id, flush=True)
            self.phase = "failed"
            handle = state.get("task_handle")
            if handle is None or handle.done():
                self.close(state, transfers=False)
            raise

    def present(self, state):
        requested = self._check(state)
        if self.phase == "previewed" or state.get("PREFLIGHT_ONLY"):
            if state.get("WORKSPACE_READY"):
                self.close(state)
            print("Preflight only. No run output was requested.")
            return
        if self.phase == "presented":
            print("Run", state.get("run_id"), "·", getattr(state.get("result"), "outcome", "unknown"))
            return
        if self.phase != "completed" or state.get("result") is None:
            print("No completed result. See the first diagnostic above.")
            return
        if self.request != requested or self.selection != _selection(state):
            self.close(state)
            raise RuntimeError("Inputs changed. Run the task again before displaying results.")
        self.phase = "presented"
        if self.regional:
            self.close(state, transfers=False)
            return
        try:
            state["STARTUP"]["Этап"] = "Проверка файлов и выдача"
            present_result(state)
            state["STARTUP"]["Этап"] = "Результаты"
        finally:
            if not state.get("KEEP_OPEN", False):
                self.close(state, transfers=False)

"""Execution adapters for ordinary and regional notebook requests."""
from __future__ import annotations

from collections import Counter
from math import isfinite

from stratbox.core.runtime import ProviderPolicy
from stratbox.sdk.space import DataSpace, SharedRoot


def policy(state, mode):
    disabled = state["NETWORK"] == "offline" or mode in ("offline", "rebuild") or state.get("OPEN_RUN_ID") is not None
    return ProviderPolicy(discovery=state["PROVIDER_DISCOVERY"],
                          http="disabled" if disabled else state["HTTP_POLICY"])


def publication_request(state):
    """Validate opt-in before opening a location or preparing a new run."""
    run_id = state.get("OPEN_RUN_ID")
    resume = state.get("RESUME_PUBLICATION", False)
    if type(resume) is not bool:
        raise TypeError("RESUME_PUBLICATION must be True or False.")
    if run_id is not None and (type(run_id) is not str or not run_id.strip() or run_id != run_id.strip()):
        raise ValueError("OPEN_RUN_ID must be an exact saved run ID or None.")
    if resume and run_id is None:
        raise ValueError("RESUME_PUBLICATION requires an explicit OPEN_RUN_ID.")
    return run_id, resume


def _reopen(space, task, run_id, *, resume, preview):
    result = space.open_result(task, run_id)
    if result.run_id != run_id:
        raise ValueError("The saved result does not match OPEN_RUN_ID.")
    if preview:
        print("Verified saved run", run_id, "· preview only. No publication or download.")
        return None
    if resume:
        if not isinstance(space.location, SharedRoot):
            raise ValueError("RESUME_PUBLICATION requires a shared directory.")
        space.location.publish(space, result)
    return result



def _shared_inputs(state, workspace, target, folder):
    """Review raw files in the chosen remote collection before importing them."""
    root = workspace.location
    relative = folder.relative_to(workspace.root).as_posix()
    print("Общая папка для входных файлов:", relative)
    selected = state.get("MANUAL_INPUTS", {})
    paths = sorted(p for p in selected if p.rpartition("/")[0] == relative)
    if not paths:
        return
    if not root.intake:
        raise PermissionError("directory.intake_denied")
    allowed = {fmt.lower().lstrip(".") for row in workspace.routes.entries
               if row.target == target for fmt in (row.formats or ())}
    available = {name for name, *_ in root.candidates(relative)
                 if not name.rpartition("/")[2].startswith(("~$", "."))
                 and name.rpartition(".")[2].lower() in (allowed or {"xlsx", "xls", "pdf", "zip", "dbf", "rar", "html"})}
    if not set(paths) <= available:
        raise ValueError("directory.manual_input_unavailable")
    if state["PREFLIGHT_ONLY"]:
        for name in paths:
            print("Manual input", repr(name), root.inspect_original(name))
        return
    declared = {}
    if state["TASK"] == "kep2" and state["OPTIONS"].get("issue"):
        from pathlib import PurePosixPath
        import re
        issue = state["OPTIONS"]["issue"]
        for path in paths:
            name = PurePosixPath(path)
            if re.fullmatch(r"(?:kep|кэп)[ _-]?2?", name.stem, re.I):
                declared[name.name] = issue
    with root.review_originals(workspace, target, paths, issues=declared, expected=selected) as plan:
        if plan.unresolved:
            print("Пропущенные или конфликтующие файлы:", len(plan.unresolved))
            raise ValueError("Проверьте имена и периоды исходных файлов в общей папке.")
        if any(item.status == "new" for item in plan.items):
            workspace.import_originals(plan)


def _task_providers(state):
    """Carry the admitted reader capability into the actual planning and execution scope."""
    if state.get("OPEN_RUN_ID") is not None:
        return None
    providers = state.get("PROVIDERS")
    if state.get("TASK") not in {"banking_forms", "dbf_csv", "regional_mart"} or "archive_reader" in (providers or {}):
        return providers
    for row in state.get("DEPENDENCY_CHECKS", ()):
        if row["group"] == "rar" and row["status"] == "optional":
            from stratbox.core.formats.archives.members import RarArchiveReader
            support = "stored" if row["reason"] == "rar_reader_unavailable" else "unavailable"
            return {**(providers or {}), "archive_reader": RarArchiveReader(support)}
    return providers


def open_workspace(state, *, root):
    TASK, DATA_ROOT, OPTIONS = state["TASK"], root, state["OPTIONS"]
    OPEN_RUN_ID, REUSE = state["OPEN_RUN_ID"], state["REUSE"]
    RUN_MODE = "offline" if OPEN_RUN_ID is not None else state["RUN_MODE"]
    NETWORK = "offline" if OPEN_RUN_ID is not None else state["NETWORK"]
    PREFLIGHT_ONLY = state["PREFLIGHT_ONLY"]
    workspace = DataSpace.open(DATA_ROOT, create=OPEN_RUN_ID is None, mode=RUN_MODE,
                               parallelism=state["MAX_PARALLEL"], provider_policy=policy(state, RUN_MODE),
                               providers=_task_providers(state),
                               network=NETWORK, reuse=REUSE, extracted_naming=state["EXTRACTED_NAMING"],
                               original_naming=state["ORIGINAL_NAMING"], original_prefix=state["ORIGINAL_PREFIX"])
    state["workspace"] = workspace
    print("Data root:", DATA_ROOT)
    if isinstance(DATA_ROOT, SharedRoot):
        print("Directory verified · imported", DATA_ROOT.imported, "· verification on delivery")
    print("Mode:", RUN_MODE, "| Publisher policy:", NETWORK, "| Reuse:", REUSE)
    if OPEN_RUN_ID is None and RUN_MODE != "rebuild":
        manual_targets = {
            "kep2": ("rosstat.short_term_indicators",),
            "escrow_history": ("cbr.project_finance.escrow",),
            "industry_apk": ("cbr.corporate_lending.debt_0105a", "cbr.corporate_lending.issuance_0104a"),
            "dbf_csv": ("cbr.reporting_forms.f101",),
            "banking_forms": ("cbr.reporting_forms.f101",),
        }.get(TASK, ())
        prepare_upload = TASK == "kep2"
        if TASK == "frank_rg":
            prepare_upload = bool(OPTIONS.get("expected_families"))
            manual_targets = OPTIONS.get("expected_families") or tuple(
                route.target for route in workspace.routes.entries if route.target.startswith("frg."))
        elif TASK == "cbr_originals":
            manual_targets = OPTIONS.get("source_ids") or ()
            if not manual_targets:
                print("Manual input folders are listed by source in preflight.items. Set PREFLIGHT_ONLY = True to preview.")
        selected = state.get("MANUAL_INPUTS", {})
        if selected:
            if (not isinstance(DATA_ROOT, SharedRoot) or type(selected) is not dict or len(selected) > 32
                    or any(type(p) is not str for p in selected)):
                raise ValueError("directory.invalid_selection")
            folders = {workspace.incoming(target, create=False).relative_to(workspace.root).as_posix()
                       for target in manual_targets}
            if any(p.rpartition("/")[0] not in folders for p in selected):
                raise ValueError("directory.unrelated_input")
            if not PREFLIGHT_ONLY:
                import re
                for expected in selected.values():
                    if (type(expected) is not tuple or len(expected) != 2 or type(expected[0]) is not int
                            or not 0 <= expected[0] <= 256 * 1024**2 or type(expected[1]) is not str
                            or not re.fullmatch("[a-f0-9]{64}", expected[1])):
                        raise ValueError("directory.approval_required")
        checked = set()
        for target in sorted(manual_targets):
            directory = workspace.incoming(target, create=prepare_upload and not PREFLIGHT_ONLY)
            if directory in checked:
                continue
            checked.add(directory)
            if isinstance(DATA_ROOT, SharedRoot):
                _shared_inputs(state, workspace, target, directory)
            else:
                print("Source folder:", directory)
        if TASK == "escrow_history":
            print("For manual input use DDMMYYYY.xlsx or DDMMYYYY.html, e.g. 01062026.xlsx or 01102020.html.")
        elif TASK == "industry_apk":
            print("For manual input use the publisher filenames 01_05_A_Debt_corp_YYYYMMDD.xlsx and "
                  "01_04_A_New_loans_corp_YYYYMMDD.xlsx.")
        elif TASK in ("dbf_csv", "banking_forms"):
            print("Use FORM-YYYYMMDD files, e.g. 101-20260401.dbf, .zip or .rar.")
        elif TASK == "kep2":
            print("Use YYYY-MM.xlsx, e.g. 2026-09.xlsx, or set issue explicitly for KEP2.xlsx.")


def run_task(state):
    from stratbox.sdk.notebook import display_analytical_progress

    workspace, TASK, OPTIONS = state["workspace"], state["TASK"], state["OPTIONS"]
    OPEN_RUN_ID, resume = publication_request(state)
    PREFLIGHT_ONLY, DISCOVER = state["PREFLIGHT_ONLY"], state["DISCOVER"]
    SHOW_PROGRESS, FILE_PREVIEW_LIMIT = state["SHOW_PROGRESS"], state["FILE_PREVIEW_LIMIT"]
    PROGRESS_DETAIL, PROGRESS_POLL_SECONDS = state["PROGRESS_DETAIL"], state["PROGRESS_POLL_SECONDS"]
    result = None
    task_handle = None
    preflight = None
    report = state.setdefault("STARTUP", {})
    if OPEN_RUN_ID is None:
        report["Этап"] = "Проверка задания"
        try:
            if TASK == "banking_forms":
                from stratbox.sdk.analytical.forms.banking import selected_subjects
                subjects = selected_subjects(**OPTIONS)
                print("Selected registrations per form and namespace:",
                      {code: dict(Counter(row[0] for row in rows)) for code, rows in subjects.items()})
            plan = workspace.prepare(TASK, **OPTIONS)
            if DISCOVER:
                report["Этап"] = "Поиск публикаций"
            preflight = workspace.preflight(plan, discover=True) if DISCOVER else workspace.preflight(plan)
            state["preflight"] = preflight
            print("Preflight:", preflight.summary(), flush=True)
            if PREFLIGHT_ONLY:
                preview_items = getattr(preflight, "items", ())
                if isinstance(preview_items, (tuple, list)):
                    for item in preview_items[:FILE_PREVIEW_LIMIT]:
                        if state.get("REQUIRE_SHARED"):
                            print(item.target, item.issue, item.action)
                        else:
                            print(item.target, item.issue, item.action, item.path, item.reason)
                    print("Full review: preflight.items | Gaps: preflight.gaps")
        finally:
            if PREFLIGHT_ONLY:
                workspace.close()
                state["WORKSPACE_READY"] = False

    if not PREFLIGHT_ONLY:
        report["Этап"] = "Выполнение"
    if OPEN_RUN_ID is not None:
        report["Этап"] = "Открытие выпуска"
        result = _reopen(workspace, TASK, OPEN_RUN_ID, resume=resume, preview=PREFLIGHT_ONLY)
        if result is not None:
            print("Reopened run", result.run_id)
    elif PREFLIGHT_ONLY:
        print("Preflight only. Data root closed. Set PREFLIGHT_ONLY = False and rerun Workspace and Run to execute.")
    elif SHOW_PROGRESS:
        if not isinstance(PROGRESS_DETAIL, str) or PROGRESS_DETAIL not in ("compact", "standard", "detailed"):
            raise ValueError("PROGRESS_DETAIL must be compact, standard or detailed.")
        try:
            valid_poll_interval = (type(PROGRESS_POLL_SECONDS) in (int, float)
                                   and PROGRESS_POLL_SECONDS > 0 and isfinite(PROGRESS_POLL_SECONDS))
        except OverflowError:
            valid_poll_interval = False
        if not valid_poll_interval:
            raise ValueError("PROGRESS_POLL_SECONDS must be a finite positive number.")

        def show_run_progress(handle):
            try:
                display_analytical_progress(handle, detail=PROGRESS_DETAIL, poll_interval=PROGRESS_POLL_SECONDS)
            except Exception as error:
                print(f"Progress display stopped ({type(error).__name__}). Waiting for the task result.")

        task_handle = state["task_handle"] = workspace.submit(plan)
        try:
            print(f"Run ID: {task_handle.run_id}")
            show_run_progress(task_handle)
            result = task_handle.result()
        except KeyboardInterrupt:
            task_handle.cancel()
            print("Cancellation requested. Wait for active calls to close. "
                  "Resume waiting with result = task_handle.result().")
            show_run_progress(task_handle)
            result = task_handle.result()
    else:
        result = workspace.run(plan)

    state["result"] = result
    if result is not None:
        from stratbox.sdk.notebook_diagnostics import record_outcome
        record_outcome(state, result)
        status = (result.manifest.get("outcome") or {}).get("execution")
        if status in ("failed", "cancelled", "unknown", "partial"):
            print("STRATBOX", status.upper(), "· Check Results for diagnostics and verified files.")


def review_regional(state, *, root):
    DATA_ROOT, ARCHIVE_FOLDER = root, state["ARCHIVE_FOLDER"]
    if state.get("OPEN_RUN_ID") is not None:
        return
    with DataSpace.open(DATA_ROOT, mode="offline", network="offline", provider_policy=policy(state, "offline")) as space:
        for target in ("cbr.project_finance.escrow", "fns.1yur", "fns.sme", "rosstat.population_municipalities",
                       "rosstat.socioeconomic_regions.industrial_production"):
            folder = space.incoming(target, create=False)
            print(target, folder.relative_to(space.root) if isinstance(root, SharedRoot) else folder)
            if isinstance(root, SharedRoot) and state.get("RUN_MODE") != "rebuild":
                _shared_inputs(state, space, target, folder)
        if ARCHIVE_FOLDER is not None:
            print("Historical records to review with the plan:", ARCHIVE_FOLDER)


def run_regional(state, *, root):
    NETWORK, REUSE, DATA_ROOT = state["NETWORK"], state["REUSE"], root
    ARCHIVE_FOLDER, PROFILE = state["ARCHIVE_FOLDER"], state["PROFILE"]
    MAX_PARALLEL, ALLOW_PARTIAL = state["MAX_PARALLEL"], state["ALLOW_PARTIAL"]
    AS_OF, DATE_TO, NETWORK_TARGETS = state["AS_OF"], state["DATE_TO"], state["NETWORK_TARGETS"]
    COVERAGE_ZIP, PREFLIGHT_ONLY = state["COVERAGE_ZIP"], state["PREFLIGHT_ONLY"]
    IN_COLAB, AUTO_DOWNLOAD = state["IN_COLAB"], state["AUTO_DOWNLOAD"]
    opening, resume = publication_request(state)
    if opening is not None:
        NETWORK = "offline"
    result = None
    books = ()
    mode = "offline" if NETWORK == "offline" or opening is not None else state["RUN_MODE"]
    print("Regional data root:", DATA_ROOT, "| Publisher policy:", NETWORK, "| Reuse:", REUSE, flush=True)
    with DataSpace.open(DATA_ROOT, create=opening is None and not isinstance(root, SharedRoot), mode=mode, network=NETWORK, reuse=REUSE,
                        parallelism=MAX_PARALLEL, provider_policy=policy(state, mode),
                        providers=_task_providers(state) if opening is None else None) as space:
        if opening is not None:
            state.setdefault("STARTUP", {})["Этап"] = "Открытие выпуска"
            result = _reopen(space, "regional_mart", opening, resume=resume, preview=PREFLIGHT_ONLY)
        else:
            state.setdefault("STARTUP", {})["Этап"] = "Проверка задания"
            inputs = {} if ARCHIVE_FOLDER is None else {"archive_folder": ARCHIVE_FOLDER}
            inputs.update({key: value for key, value in (("as_of", AS_OF), ("date_to", DATE_TO),
                           ("network_targets", NETWORK_TARGETS)) if value is not None})
            plan = space.prepare("regional_mart", profile=PROFILE, prepare="missing",
                                 allow_partial=ALLOW_PARTIAL, **inputs)
            preflight = space.preflight(plan)
            print("Preflight:", preflight.summary(), flush=True)
            state["preflight"] = preflight
            for publisher in sorted({i.target.partition(".")[0] for i in preflight.items}):
                rows = [i for i in preflight.items if i.target.partition(".")[0] == publisher]
                print(publisher.upper(), "| targets", len({i.target for i in rows}),
                      "| decisions", dict(Counter(i.action for i in rows)))
            if NETWORK == "cbr":
                print("FNS and Rosstat use local inputs only under this policy.")
            if ARCHIVE_FOLDER is not None:
                archive = [item for item in preflight.items
                           if item.role == "records" and item.target in {"fns.1yur", "fns.sme"}]
                print("FNS records:", dict(Counter(item.action for item in archive)))
                for reason in dict.fromkeys(item.reason for item in archive if item.reason):
                    print(reason)
            if PREFLIGHT_ONLY:
                for item in getattr(preflight, "gaps", ())[:12]:
                    print(item.target, item.issue, item.action, "" if isinstance(root, SharedRoot) else item.path)
                print("Full review: preflight.items | Gaps: preflight.gaps")
            if not PREFLIGHT_ONLY:
                state["STARTUP"]["Этап"] = "Выполнение"
                result = space.run(plan)
        if result is not None:
            from stratbox.sdk.notebook_diagnostics import record_outcome
            state["result"] = result
            record_outcome(state, result)
            state["STARTUP"]["Этап"] = "Проверка файлов и выдача"
            books = result.downloads()
            state["STARTUP"]["Проверено файлов"] = len(books)
            state["STARTUP"]["Выдача"] = f"книг доступно = {len(books)}"
            if IN_COLAB and AUTO_DOWNLOAD and books and not COVERAGE_ZIP:
                from stratbox.sdk.notebook_output import offer_files
                offer_paths = offer_files(state, space, result)
            if COVERAGE_ZIP and books:
                from contextlib import ExitStack
                with ExitStack() as pending:
                    download = pending.enter_context(space.export_zip(result, mode="edition", include_coverage=True))
                    coverage_zip = download.path
                    print("Verified books and coverage.json:", coverage_zip.name if isinstance(root, SharedRoot) else coverage_zip, "SHA256", download.sha256)
                    print("Call download_session.close() after downloading.")
                    download_session = pending.pop_all()
                    state.update(download_session=download_session, download=download, coverage_zip=coverage_zip)
    state["books"] = books
    if result is not None:
        print("Outcome", result.outcome, "· Run", result.run_id)
        if not isinstance(root, SharedRoot):
            print("Run manifest:", result.manifest_path)
        from stratbox.sdk.notebook import publication_review
        for line in publication_review(result.manifest):
            print(line)
        for warning in result.manifest.get("warnings", ()):
            print("See run diagnostics." if isinstance(root, SharedRoot) else warning)
        if books:
            print("Result snapshot", result.snapshot_id)
            print("Input snapshot", result.manifest.get("input_snapshot"))
            if not isinstance(root, SharedRoot):
                print("Use books for the saved paths. Reopen the run inside DataSpace for additional verified reads.")
            if not COVERAGE_ZIP:
                print("Set COVERAGE_ZIP = True and rerun to export the verified books with coverage.json.")
            for book in books:
                print(book.name if isinstance(root, SharedRoot) else book)
        else:
            print("No books delivered. Inspect the inputs and the run manifest.")
    else:
        print("Preflight only. No archive import or edition requested.")
    if IN_COLAB and AUTO_DOWNLOAD and books:
        offered = 0
        state["STARTUP"]["Отправка в браузер"] = "недоступна"
        try:
            from google.colab import files
        except ImportError:
            print("Browser downloads are unavailable. Use the verified paths or reopen the run.")
            files = None
        paths = (coverage_zip,) if COVERAGE_ZIP else offer_paths
        if files:
            state["STARTUP"]["Отправка в браузер"] = f"0/{len(paths)}"
        for book in (paths if files else ()):
            try:
                files.download(str(book))
                offered += 1
                state["STARTUP"]["Отправка в браузер"] = f"{offered}/{len(paths)} · получение не подтверждено"
                print("Offered to the browser. Receipt is unconfirmed.")
            except Exception as error:
                print(f"Browser download failed ({type(error).__name__}). Reopen run {result.run_id}.")
    if (result is not None and state.get("RAISE_ON_FAILURE", False)
            and result.outcome in ("failed", "cancelled", "unknown")):
        raise RuntimeError(f"Stratbox {result.outcome} · {result.run_id}")


def replay_regional(state, *, root):
    DATA_ROOT, PROFILE, ALLOW_PARTIAL = root, state["PROFILE"], state["ALLOW_PARTIAL"]
    result, books = state.get("result"), state.get("books", ())
    REPLAY, PREFLIGHT_ONLY = state["REPLAY"], state["PREFLIGHT_ONLY"]
    replay_books = ()
    if REPLAY and state.get("OPEN_RUN_ID") is not None:
        print("Replay skipped for a saved run. Clear OPEN_RUN_ID and RESUME_PUBLICATION to start a new calculation.")
    elif REPLAY and not PREFLIGHT_ONLY:
        if result is None or not books:
            raise RuntimeError("Build an edition before replaying its snapshot.")
        # Reproduce against local evidence without attaching a delivery adapter.
        work = root.cache if isinstance(root, SharedRoot) else DATA_ROOT
        with DataSpace.open(work, create=False, mode="offline", network="offline", provider_policy=policy(state, "offline")) as space:
            replay = space.run("regional_mart", profile=PROFILE, snapshot_id=result.snapshot_id,
                               allow_partial=ALLOW_PARTIAL)
            replay_books = replay.downloads()
            print(replay.outcome, *(p.name if isinstance(root, SharedRoot) else p for p in replay_books), sep="\n")
    state["replay_books"] = replay_books

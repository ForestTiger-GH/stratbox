"""Presentation and repeatable transfers of verified notebook results."""
from __future__ import annotations

from collections import Counter
from contextlib import ExitStack
from itertools import islice
from pathlib import Path


def clear_transfer(state):
    session = state.pop("download_session", None)
    if session is not None:
        session.close()
    for key in ("download", "downloads", "coverage_zip", "main_products", "verified_files", "files", "reports"):
        state.pop(key, None)


def offer_files(state, workspace, result):
    """Hold verified copies for asynchronous readers after releasing the data root."""
    with ExitStack() as pending:
        offer = pending.enter_context(workspace.export_files(result, mode="exact"))
        state.update(download=offer, download_session=pending.pop_all())
    return offer.paths


def present_result(state):
    """Offer the saved selection without starting a new calculation."""
    result = state["result"]
    workspace = state.get("workspace")
    IN_COLAB = state.get("IN_COLAB", False)
    AUTO_DOWNLOAD = state.get("AUTO_DOWNLOAD", False)
    ZIP_FOLDER = state.get("ZIP_FOLDER")
    ZIP_MEMBER_IDS = state.get("ZIP_MEMBER_IDS")
    clear_transfer(state)
    preview_limit = state.get("FILE_PREVIEW_LIMIT", 12)
    if preview_limit is not None and (type(preview_limit) is not int or preview_limit < 0):
        raise ValueError("FILE_PREVIEW_LIMIT must be a nonnegative integer or None.")


    def preview(items):
        yield from islice(items, preview_limit)
        if preview_limit is not None and len(items) > preview_limit:
            print(f"  +{len(items) - preview_limit} more. See the run manifest or set FILE_PREVIEW_LIMIT = None.")


    def measured(value, unit=""):
        if value is None:
            return "unavailable"
        if isinstance(value, float):
            return f"{value:.6g}{unit}"
        return f"{value}{unit}"


    def fields(values, keys, unit=""):
        return ", ".join(f"{key}={measured(values.get(key), unit)}" for key in keys)


    def show_execution_measurements(manifest):
        if manifest.get("reused_from"):
            print("Reused verified edition from run", manifest["reused_from"], manifest.get("reuse"))
            return
        timing = manifest.get("timing") or {}
        elapsed = timing.get("total_seconds")
        if elapsed is None:
            elapsed = (manifest.get("metrics") or {}).get("elapsed_seconds")
        print("Run time before manifest publication:", measured(elapsed, " s"))
        phases = ("discovery", "acquisition", "extraction", "calculation", "rendering",
                  "delivery", "reporting", "state_update")
        intervals = {phase: timing.get(f"{phase}_seconds") for phase in phases}
        print("Stage intervals (may overlap, delivery is local):", fields(intervals, phases, " s"))

        workers = timing.get("worker_time") or {}
        seconds = workers.get("seconds_by_phase") or {}
        completed = workers.get("completed_by_phase") or {}
        worker_phases = dict.fromkeys((*seconds, *completed))
        print("Summed worker time:", ", ".join(
            f"{phase}={measured(seconds.get(phase), ' s')} "
            f"({measured(completed.get(phase))} completed)" for phase in worker_phases
        ) or "unavailable")

        parallelism = manifest.get("parallelism") or {}
        print("Parallelism:", fields(parallelism, ("configured_workers", "peak_active_workers")))
        capacity = ("configured_active_runs", "configured_network", "configured_storage_write",
                    "configured_http_per_origin")
        if any(parallelism.get(key) is not None for key in capacity):
            print("Pool limits:", fields(parallelism, capacity))
        http = ("peak_active_downloads", "peak_streaming_downloads")
        if any(parallelism.get(key) is not None for key in http):
            print("HTTP peaks:", fields(parallelism, (*http, "http_measurement_scope")))

        traffic = parallelism.get("http_traffic")
        if traffic:
            print("HTTP exchanges:", fields(traffic, ("calls", "responses", "not_modified", "peak_active", "capacity")))
            print("Completed HTTP bodies (excludes headers and interrupted reads):",
                  fields(traffic, ("wire_bytes", "response_bytes"), " B"))

        work = manifest.get("progress_work") or {}
        units = work.get("units") or {}
        if units.get("stages"):
            print("Distinct units reaching each stage (may overlap):", fields(units["stages"], units["stages"]))
        if units.get("longest_action"):
            print("Longest completed batch action:", fields(units["longest_action"], ("key", "phase", "elapsed_seconds")))
        if units.get("journal_error"):
            print("Stage journal unavailable:", units["journal_error"])
        if manifest.get("reused_from"):
            print("Verified output reused from run", manifest["reused_from"])
        print("Logical commands:", fields(work.get("logical") or {}, (
            "total_status", "known", "settled", "succeeded", "failed", "partial",
            "cancelled", "unknown", "blocked", "skipped")))
        service = (manifest.get("physical_work") or {}).get("service") or {}
        print("Unique service invocations:", fields(service, (
            "invocations_started", "invocations_finished", "backend_raised")))
        print("Work reuse (counters can overlap):", fields(work.get("physical") or {}, (
            "scope", "cache_hits", "joined_consumers", "invocations_avoided")))

        resources = manifest.get("resources") or {}
        print("Managed memory peaks:", fields(resources.get("values") or {}, (
            "peak_resident_bytes", "peak_working_bytes", "peak_owned_bytes"), " B"))
        rss = {when: (resources.get(f"process_memory_{when}") or {}).get("peak_rss_bytes")
               for when in ("before", "after")}
        if any(value is not None for value in rss.values()):
            print("Process-lifetime RSS peak (may include earlier runs):", fields(rss, rss, " B"))
        storage = {when: (resources.get(f"storage_{when}") or {}).get("physical") or {}
                   for when in ("before", "after")}
        print("Storage accounted for by its owner (excluding output files):")
        for key in ("owner_accounted_bytes", "object_bytes"):
            before, after = (storage[when].get(key) for when in ("before", "after"))
            change = f"{after - before:+d} B" if before is not None and after is not None else "unavailable"
            print(f"  {key} | before={measured(before, ' B')} | after={measured(after, ' B')} | change={change}")


    def show_coverage(coverage):
        from stratbox.sdk._summary import fulfillment_summary

        fulfillment = fulfillment_summary(coverage.get("fulfillment")) or {}
        identity = ("run_id", "scope_id", "rule_id", "phase", "basis_identity", "expectation_identity")
        records = {tuple(record[field] for field in identity): record
                   for record in fulfillment.get("records", ())}
        links = fulfillment.get("inventory_links", {})
        for name, group in coverage.get("groups", {}).items():
            scope = (fields(group, ("expected", "remaining")) if group.get("closed")
                     else f"{fields(group, ('known',))} (open inventory, total unknown)")
            print(f"{name} | {fields(group, ('source', 'required'))} | {scope} | "
                  f"{fields(group, ('processed', 'missing', 'failed', 'not_attempted'))}")
            if group.get("closed"):
                print(f"  Processed {group.get('processed')} of {group.get('expected')} requested units.")
            else:
                print("  The observed inventory does not establish full period coverage.")
            if name in links:
                record = records.get(tuple(links[name]))
                if record is None:
                    print("  Fulfillment: linked record unavailable in this page.")
                else:
                    details = ("rule_id", "phase", "status") + tuple(
                        key for key in ("counts", "admission", "reason_code") if record[key] is not None)
                    print("  Fulfillment:", fields(record, details))

        gaps = [(name, key, unit) for name, inventory in (coverage.get("units_by_group") or {}).items()
                for key, unit in inventory.items() if unit.get("status") != "processed"]
        if gaps:
            print("Coverage gaps:", len(gaps))
            for name, key, unit in preview(gaps):
                details = [str(d.get("code") or d.get("message") or d) if isinstance(d, dict) else str(d)
                           for d in unit.get("diagnostics", ())]
                detail = unit.get("detail")
                if detail and hasattr(detail, "get"):
                    details.extend(item["code"] for item in detail.get("failures", ())
                                   if hasattr(item, "get") and item.get("code"))
                    if not details:
                        details.append(str(detail))
                elif detail:
                    details.append(str(detail))
                details = list(dict.fromkeys(details))
                print(f"  {name} | {key} | {unit.get('status')} | {', '.join(details)[:320]}")
        related = coverage.get("related_obligations") or ()
        if related:
            print("Related obligations (up to 5 shown, see run manifest):")
            for record in related[:5]:
                print(" ", fields(record, ("run_id", "rule_id", "phase", "status", "coverage_status")))


    manifest = result.manifest
    run_id = manifest["task"]["run_id"]
    outcome = manifest["outcome"]
    print("Run ID:", run_id, "| Execution:", outcome["execution"], "| Coverage:", outcome["coverage"], flush=True)

    files, downloads = result.presentation()
    startup = state.setdefault("STARTUP", {})
    startup["Проверено файлов"] = len(files)
    main_products, reports = [], []
    if "space_members" in manifest:
        # The verified paths follow the saved selection. Earlier revisions can share a public name.
        verified_files = {}
        verified_reports = {path.name: path for path in result.reports()}
        downloadable = set(downloads)
        layers = Counter()
        companions = 0
        for ref, path in zip(result.selection, files, strict=True):
            layers[ref.role] += 1
            if path not in downloadable:
                if result.member_role(ref) == "metadata":
                    companions += 1
                verified_files[ref.key] = path
                continue
            role = result.member_role(ref)
            group = reports if role == "report" else main_products
            group.append({"name": ref.relative_path, "role": role, "required": True,
                          "path": path, "delivery": "confirmed"})
        for product in manifest.get("products") or ():
            if product["role"] == "report":
                path = verified_reports.pop(product.get("name"), None)
                delivery = product["delivery"]
                if delivery == "confirmed" and path is None:
                    delivery = "unavailable"
                reports.append({**product, "path": path, "delivery": delivery})
            elif product["delivery"] != "confirmed":
                main_products.append(product)
        for name, path in verified_reports.items():
            reports.append({"name": name, "role": "report", "delivery": "confirmed",
                            "required": False, "path": path})
        print("Verified space members by layer:", dict(layers))
        print("Primary files:", len(downloads), "| Companion metadata:", companions,
              "| Verified reports:", sum(item["delivery"] == "confirmed" for item in reports))
    else:
        verified_files = {path.relative_to(result.output_dir).as_posix(): path for path in files}
        for product in manifest.get("products") or ():
            path = verified_files.pop(product.get("name"), None)
            delivery = product["delivery"]
            if delivery == "confirmed" and path is None:
                delivery = "unavailable"
            group = reports if product["role"] == "report" else main_products
            group.append({**product, "delivery": delivery, "path": path})

    delivery_counts = Counter(product["delivery"] for product in main_products)
    delivery_summary = ", ".join(f"{count} {status}" for status, count in sorted(delivery_counts.items()))
    startup["Выдача"] = delivery_summary or "no main products"
    print("Delivery (main products):", startup["Выдача"])
    from stratbox.sdk.notebook import publication_review
    for line in publication_review(manifest):
        print(line)
    from stratbox.sdk.notebook_diagnostics import failure_details
    if "Публикации источника" in startup:
        print("Публикации источника ·", startup["Публикации источника"])
    for detail in failure_details(manifest):
        print("Diagnostic:", detail)
    if manifest.get("failure"):
        failure = manifest["failure"]
        print(failure.get("code", failure.get("type", "Failure")), failure.get("message", ""))

    show_coverage(manifest.get("coverage") or {})
    show_execution_measurements(manifest)

    journal = manifest.get("journal", {})
    if journal.get("source_state_failure"):
        print("Saved source index update:", journal["source_state_failure"]["message"])
    if journal.get("diagnostic_counts"):
        print("Diagnostics:", journal["diagnostic_counts"])

    metrics = manifest.get("metrics", {})
    if metrics.get("forms") and not manifest.get("reused_from"):
        if metrics.get("first_workbook"):
            print("First workbook prepared:", metrics["first_workbook"],
                  measured(metrics["first_workbook_seconds"], " s"))
        for code, report in metrics["forms"].items():
            calendar = report.get("calendar") or {}
            sources = Counter()
            for issue in report.get("issues", {}).values():
                original = issue.get("original") or {}
                sources["http" if original.get("http_status") else original.get("kind") or "unavailable"] += 1
            print("Form", code, "|", report.get("status", "pending"), "| Inputs:", dict(sources),
                  "| Prepared after:", measured(report.get("ready_after_seconds"), " s"))
            print("  Calendar:", fields(calendar, ("requested_date_to", "date_to", "observed_through",
                                                  "freshness", "closed")))
        if metrics.get("index_error"):
            print("Publication index error:", metrics["index_error"].get("code"))
    if metrics.get("phase") == "awaiting_confirmation" and metrics.get("confirmation"):
        print("Confirmation code for the published preview:", metrics["confirmation"])

    try:
        from IPython.display import FileLink, display
    except ImportError:
        FileLink = display = None


    def show_file(path):
        if state.get("REQUIRE_SHARED"):
            print("Рабочая копия:", path.relative_to(workspace.root) if path.is_relative_to(workspace.root) else path.name)
            return
        print(path)
        if not IN_COLAB and display is not None and path.is_relative_to(Path.cwd()):
            display(FileLink(str(path.relative_to(Path.cwd()))))


    def show_products(title, products):
        available = sum(product["delivery"] == "confirmed" for product in products)
        print(f"{title}: {available} available and confirmed")
        for product in preview(products):
            name = product.get("name") or product["product_key"]
            delivery = product["delivery"]
            if delivery == "confirmed":
                show_file(product["path"])
            else:
                print(f"{name} | {product['role']} | {delivery}")


    if outcome["coverage"] in {"unknown", "partial", "none", "conflicted"} or (
            files and outcome["execution"] != "succeeded"):
        print("Coverage or execution is limited. Review coverage and delivery before using the files.")

    show_products("Main products", main_products)
    show_products("Reports", reports)
    if verified_files:
        print("Other verified files:")
        for path in preview(verified_files.values()):
            show_file(path)
    print("Run manifest:")
    show_file(result.manifest_path)

    if state.get("DOWNLOAD_ZIP", False) and ZIP_FOLDER is None and not downloads:
        print("ZIP skipped. This run has no downloadable results. Choose a published folder to export separately.")
    elif state.get("DOWNLOAD_ZIP", False):
        if ZIP_MEMBER_IDS is not None and ZIP_FOLDER is None:
            raise ValueError("Select ZIP_FOLDER before choosing individual ZIP_MEMBER_IDS.")
        if ZIP_FOLDER is not None:
            selection = workspace.folder(ZIP_FOLDER)
            if ZIP_MEMBER_IDS is not None:
                selection = selection.select(member_ids=ZIP_MEMBER_IDS)
            zip_mode = "folder"
        else:
            selection = result
            zip_mode = "replay" if manifest.get("task", {}).get("name") in ("dbf_csv", "cbr_originals") else "exact"
        # Colab reads asynchronously. Retain the temporary file until the host is done.
        with ExitStack() as pending:
            download = pending.enter_context(workspace.export_zip(selection, mode=zip_mode))
            print("Selected for ZIP:", download.descriptor.count, "files |", download.descriptor.input_bytes, "bytes")
            print("Temporary ZIP:", len(download.members), "members |", download.size, "bytes |", download.sha256)
            show_file(download.path)
            download_session = pending.pop_all()
        state.update(download_session=download_session, download=download)
        print("After downloading, call download_session.close() to remove the temporary ZIP.")
        downloads = (download.path,)
    state.update(files=files, downloads=downloads, main_products=main_products, reports=reports,
                 verified_files=verified_files, run_id=run_id)
    if (AUTO_DOWNLOAD or state.get("DOWNLOAD_ZIP", False)) and IN_COLAB and downloads:
        if workspace is not None and not state.get("DOWNLOAD_ZIP", False):
            downloads = offer_files(state, workspace, result)
        try:
            startup["Отправка в браузер"] = "недоступна"
            from google.colab import files as colab_files
        except Exception as error:
            print(f"Browser downloads unavailable ({type(error).__name__}). Run ID {run_id}. "
                  "Use the paths shown above.")
        else:
            offered = 0
            startup["Отправка в браузер"] = f"0/{len(downloads)}"
            for path in downloads:
                try:
                    colab_files.download(str(path))
                    offered += 1
                    startup["Отправка в браузер"] = f"{offered}/{len(downloads)} · получение не подтверждено"
                    print("Offered to the browser. Receipt is unconfirmed.")
                except Exception as error:
                    print(f"Browser download failed ({type(error).__name__}). Run ID {run_id}. "
                          f"Open the file manually at {path}")
    if state.get("RAISE_ON_FAILURE", False) and outcome["execution"] in ("failed", "cancelled", "unknown"):
        raise RuntimeError(f"Stratbox {outcome['execution']} · {run_id}")

from __future__ import annotations

import json
import os
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import psutil
import leanclient
from leanclient import DocumentContentChange, LeanClientPool, LeanLSPClient


PROJECT = Path(os.environ["EIS_LEANCLIENT_PROJECT"]).resolve()
REPORT_PATH = Path(os.environ.get("EIS_LEANCLIENT_REPORT", "leanclient-smoke-report.json"))
GOOD = "EISLeanclientSmoke/Good.lean"
GOOD_TWO = "EISLeanclientSmoke/GoodTwo.lean"
BAD = "LSPFixtures/Bad.lean"

report: dict = {
    "experiment": "EIS-LEANCLIENT-LSP-INTEGRATION-001",
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "status": "RUNNING",
    "inputs": {
        "leanclient_version": getattr(leanclient, "__version__", "package-metadata-0.13.2"),
        "python_version": sys.version,
        "platform": platform.platform(),
        "project_path": str(PROJECT),
        "expected_lean_toolchain": "leanprover/lean4:v4.36.0",
        "expected_leanclient": "0.13.2",
        "worker_count": 2,
    },
    "checks": {},
}


def diagnostics_summary(result) -> dict:
    diagnostics = list(result.diagnostics)
    return {
        "success": bool(result.success),
        "diagnostic_count": len(diagnostics),
        "diagnostics": [
            {
                "severity": item.get("severity"),
                "message": item.get("message", ""),
                "range": item.get("range"),
            }
            for item in diagnostics
        ],
    }


def worker_diagnostic_task(file_client):
    # The interval encloses the actual LSP diagnostics request, not the
    # deliberate scheduling hold below.
    started = time.perf_counter()
    result = file_client.get_diagnostics()
    ended = time.perf_counter()
    server_pid = file_client.client.process.pid
    worker_pid = os.getpid()
    try:
        rss = psutil.Process(server_pid).memory_info().rss
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        rss = None
    # Keep the pool task occupied long enough to make worker scheduling
    # observable. This sleep is NOT included in the LSP request interval.
    time.sleep(0.75)
    return {
        "file": file_client.file_path,
        "worker_pid": worker_pid,
        "lean_server_pid": server_pid,
        "started_monotonic": started,
        "ended_monotonic": ended,
        "duration_seconds": ended - started,
        "lean_server_rss_bytes": rss,
        "diagnostics": diagnostics_summary(result),
    }


def require(condition: bool, message: str):
    if not condition:
        raise AssertionError(message)



if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()

    try:
        require(PROJECT.is_dir(), f"Lean project directory missing: {PROJECT}")

        # Single-server LSP checks: good theorem, false theorem, and in-memory edit.
        client = LeanLSPClient(str(PROJECT), initial_build=False, prevent_cache_get=True)
        try:
            started = time.perf_counter()
            good = client.get_diagnostics(GOOD)
            good_elapsed = time.perf_counter() - started
            good_summary = diagnostics_summary(good)
            require(good_summary["success"], f"Known-good theorem failed: {good_summary}")
            report["checks"]["known_good_theorem"] = {
                **good_summary,
                "duration_seconds": good_elapsed,
                "lean_server_pid": client.process.pid,
            }

            bad = client.get_diagnostics(BAD)
            bad_summary = diagnostics_summary(bad)
            has_error = any(
                d.get("severity") == 1 for d in bad_summary["diagnostics"]
            )
            require(not bad_summary["success"] and has_error,
                    f"Deliberately false theorem was not rejected with an error: {bad_summary}")
            report["checks"]["deliberately_false_theorem"] = {
                **bad_summary,
                "lean_server_pid": client.process.pid,
                "error_severity_1_observed": has_error,
            }

            before = client.get_file_content(GOOD)
            edit = DocumentContentChange(
                text="-- EIS LSP in-memory edit verification\n",
                start=[0, 0],
                end=[0, 0],
            )
            client.update_file(GOOD, [edit])
            after = client.get_file_content(GOOD)
            require(after.startswith("-- EIS LSP in-memory edit verification\n"),
                    "In-memory document edit was not reflected by the language server.")
            edited_diag = client.get_diagnostics(GOOD)
            edited_summary = diagnostics_summary(edited_diag)
            require(edited_summary["success"],
                    f"Diagnostics failed after in-memory edit: {edited_summary}")
            report["checks"]["document_edit_roundtrip"] = {
                "content_changed_in_lsp_memory": before != after,
                "edit_prefix_observed": after.startswith("-- EIS LSP in-memory edit verification\n"),
                "diagnostics": edited_summary,
                "lean_server_pid": client.process.pid,
            }
        finally:
            client.close()

        # Two independent workers, each with its own Lean language-server process.
        pool_started = time.perf_counter()
        with LeanClientPool(
            str(PROJECT),
            num_workers=2,
            max_opened_files=1,
            initial_build=False,
            prevent_cache_get=True,
        ) as pool:
            futures = [
                pool.submit(worker_diagnostic_task, GOOD),
                pool.submit(worker_diagnostic_task, GOOD_TWO),
            ]
            worker_results = [future.get(timeout=180) for future in futures]
        pool_elapsed = time.perf_counter() - pool_started

        worker_pids = {item["worker_pid"] for item in worker_results}
        server_pids = {item["lean_server_pid"] for item in worker_results}
        overlap = (
            max(item["started_monotonic"] for item in worker_results)
            < min(item["ended_monotonic"] for item in worker_results)
        )
        all_success = all(item["diagnostics"]["success"] for item in worker_results)
        require(len(worker_pids) == 2,
                f"Expected two distinct pool worker processes, observed {sorted(worker_pids)}")
        require(len(server_pids) == 2,
                f"Expected two distinct Lean server processes, observed {sorted(server_pids)}")
        require(overlap,
                "The measured Lean diagnostics request intervals did not overlap.")
        require(all_success, f"At least one worker diagnostics request failed: {worker_results}")

        report["checks"]["two_worker_pool"] = {
            "worker_count": 2,
            "distinct_worker_pids": sorted(worker_pids),
            "distinct_lean_server_pids": sorted(server_pids),
            "request_intervals_overlap": overlap,
            "pool_wall_seconds_including_startup": pool_elapsed,
            "tasks": worker_results,
        }
        report["status"] = "PASS"
    except Exception as exc:
        report["status"] = "FAIL"
        report["failure"] = {
            "type": type(exc).__name__,
            "message": str(exc),
        }
        raise
    finally:
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, indent=2, sort_keys=True))


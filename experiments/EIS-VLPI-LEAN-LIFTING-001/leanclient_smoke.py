import json
from pathlib import Path

from leanclient import LeanClientPool, LeanLSPClient

ROOT = Path(__file__).resolve().parent
PROJECT = str(ROOT)
FILES = [
    "EISVLPI/Interference.lean",
    "EISVLPI/Conjugation.lean",
]


def symbol_task(file_client):
    return {
        "path": str(file_client.file_path),
        "symbols": file_client.get_document_symbols(),
    }


def main():
    client = LeanLSPClient(PROJECT, initial_build=False)
    try:
        diagnostics_by_file = {}
        for path in FILES:
            diagnostics_by_file[path] = client.get_diagnostics(path)
    finally:
        client.close()

    with LeanClientPool(PROJECT, num_workers=2, initial_build=False) as pool:
        symbol_results = pool.map(symbol_task, FILES)

    result = {
        "leanclient_version": "0.13.2",
        "worker_count": 2,
        "files": FILES,
        "diagnostics": diagnostics_by_file,
        "symbol_results": symbol_results,
    }
    out = ROOT / "leanclient-smoke-result.json"
    out.write_text(json.dumps(result, indent=2, default=str) + "\\n")

    # LSP uses Diagnostic.severity = 1 for Error.
    for path, diagnostics in diagnostics_by_file.items():
        for diagnostic in diagnostics:
            if isinstance(diagnostic, dict):
                severity = diagnostic.get("severity")
            else:
                severity = getattr(diagnostic, "severity", None)
            assert severity not in (1, "Error", "error"), (
                f"Lean LSP reported an error in {path}: {diagnostic}"
            )

    assert len(symbol_results) == 2, symbol_results
    assert all(item["symbols"] for item in symbol_results), symbol_results
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()

#!/usr/bin/env bash
set -uo pipefail

PACKAGE_DIR="${1:?package directory required}"
WORKSPACE="${2:?workspace directory required}"
RESULTS="${3:?results directory required}"
mkdir -p "$RESULTS"

status_file="$RESULTS/status.txt"
: > "$status_file"

run_project() {
  local label="$1"
  local project="$2"
  local rc=0
  echo "===== $label ====="
  (cd "$project" && bash ci/run.sh) 2>&1 | tee "$RESULTS/$label.log"
  rc=${PIPESTATUS[0]}
  printf '%s=%s\n' "$label" "$rc" | tee -a "$status_file"
  return "$rc"
}

echo "EIS-REPRO-001 hosted reproduction"
echo "Package: $PACKAGE_DIR"
echo "Workspace: $WORKSPACE"
echo "Lean executable: $(command -v lean || true)"
echo "Cargo executable: $(command -v cargo || true)"
echo "Python: $(python3 --version 2>&1 || true)"
echo "Git: $(git --version 2>&1 || true)"
echo "Rust: $(rustc --version 2>&1 || true)"
echo "Cargo: $(cargo --version 2>&1 || true)"

(
  cd "$PACKAGE_DIR"
  sha256sum -c SHA256SUMS
) 2>&1 | tee "$RESULTS/package-sha256.log"
package_rc=${PIPESTATUS[0]}
printf 'PACKAGE_SHA256=%s\n' "$package_rc" | tee -a "$status_file"
if [ "$package_rc" -ne 0 ]; then
  exit "$package_rc"
fi

(
  cd "$PACKAGE_DIR"
  bash setup.sh "$WORKSPACE"
) 2>&1 | tee "$RESULTS/setup.log"
setup_rc=${PIPESTATUS[0]}
printf 'SETUP=%s\n' "$setup_rc" | tee -a "$status_file"
if [ "$setup_rc" -ne 0 ]; then
  exit "$setup_rc"
fi

a_phys=0
a_tian=0
b_eis=0
run_project "A-PhysTianLib-Lean-4.36.0" "$WORKSPACE/phystianlib" || a_phys=$?
run_project "A-TianKKA-Lean-4.36.0" "$WORKSPACE/tian-kka" || a_tian=$?
run_project "B-EISKKA-Lean-4.35.0" "$WORKSPACE/eis-kka" || b_eis=$?

for project in phystianlib tian-kka eis-kka; do
  if [ -d "$WORKSPACE/$project/evidence" ]; then
    mkdir -p "$RESULTS/$project-evidence"
    cp -a "$WORKSPACE/$project/evidence/." "$RESULTS/$project-evidence/"
  fi
done

printf 'A_PHYSTIANLIB=%s\nA_TIANKKA=%s\nB_EISKKA=%s\n' "$a_phys" "$a_tian" "$b_eis" | tee -a "$status_file"
if [ "$a_phys" -ne 0 ] || [ "$a_tian" -ne 0 ] || [ "$b_eis" -ne 0 ]; then
  echo "EIS-REPRO-001: FAIL (see per-project logs; no missing result is treated as PASS)"
  exit 1
fi

echo "EIS-REPRO-001: ALL THREE PROJECT CHECKS PASSED"

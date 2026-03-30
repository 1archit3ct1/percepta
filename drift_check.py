#!/usr/bin/env python3
"""
Drift Check — Autonomous Video Intelligence (Repo 06)
Validates alignment across: UI button map, DAG nodes, task.json tasks, and scaffold files.
All checks must pass before the code build loop may proceed.
"""

import json, pathlib, sys, re

ROOT    = pathlib.Path(__file__).parent
START   = ROOT / "START"
STOP    = ROOT / "STOP"
BMAP    = ROOT / "button_map.md"
DAG     = ROOT / "dependency_map.mmd"
TASK    = START / "task.json"

PASS = "\033[32mPASS\033[0m"
FAIL = "\033[31mFAIL\033[0m"

errors  = []
results = []

def check(name, condition, detail=""):
    if condition:
        results.append(f"  {PASS}  {name}")
    else:
        results.append(f"  {FAIL}  {name}" + (f" — {detail}" if detail else ""))
        errors.append(name)

# ── 1. Required root files exist ──────────────────────────────────────────────
for f in ["button_map.md", "dependency_map.mmd", "dependency_map.dot",
          "dependency_map.png", "drift_check.py"]:
    check(f"Root file exists: {f}", (ROOT / f).exists())

# ── 2. START/task.json exists and is valid JSON ───────────────────────────────
check("START/task.json exists", TASK.exists())
tasks = []
if TASK.exists():
    try:
        tasks = json.loads(TASK.read_text())
        check("task.json is valid JSON list", isinstance(tasks, list))
        check("task.json has at least 10 tasks", len(tasks) >= 10,
              f"found {len(tasks)}")
    except json.JSONDecodeError as e:
        check("task.json parses cleanly", False, str(e))

# ── 3. Every task has required fields ─────────────────────────────────────────
required_fields = {"id", "name", "description", "depends_on", "test_file"}
for t in tasks:
    missing = required_fields - set(t.keys())
    check(f"Task '{t.get('id','?')}' has all required fields",
          len(missing) == 0, f"missing: {missing}")

# ── 4. Task IDs are unique and sequential ─────────────────────────────────────
ids = [t.get("id") for t in tasks]
check("Task IDs are unique", len(ids) == len(set(ids)))
check("Task IDs are sequential integers",
      ids == list(range(1, len(ids)+1)), f"got {ids}")

# ── 5. Every task's test_file exists in STOP/tests/ ──────────────────────────
for t in tasks:
    tf = STOP / "tests" / t.get("test_file", "")
    check(f"Test file exists for task {t.get('id')}: {t.get('test_file')}",
          tf.exists(), str(tf))

# ── 6. DAG nodes map to task names ────────────────────────────────────────────
dag_text = DAG.read_text() if DAG.exists() else ""
dag_layers = ["WSL2", "CUDA", "Kafka", "Redis", "TimescaleDB",
              "Ingestion", "Detection", "Tracker", "EventPublisher",
              "EventConsumer", "Analytics", "API", "StreamServer",
              "WSGateway", "Frontend", "Prometheus", "Grafana"]
for node in dag_layers:
    check(f"DAG contains node: {node}", node in dag_text)

# ── 7. Button map covers all API routes referenced in task.json ───────────────
bmap_text = BMAP.read_text() if BMAP.exists() else ""
api_routes = ["/api/v1/cameras", "/api/v1/events", "/api/v1/analytics",
              "/api/v1/system", "/ws/events/live", "/api/v1/streams"]
for route in api_routes:
    check(f"Button map references route: {route}", route in bmap_text)

# ── 8. STOP scaffold directories exist ───────────────────────────────────────
for d in ["src/ingestion", "src/detection", "src/tracking",
          "src/streaming", "src/api", "src/ui", "tests", "wsl"]:
    check(f"STOP scaffold dir exists: {d}", (STOP / d).exists())

# ── 9. WSL environment files exist ───────────────────────────────────────────
for wf in ["wsl-launch.ps1", "setup.sh", ".wslconfig", "gpu-check.sh"]:
    check(f"WSL file exists: {wf}", (STOP / "wsl" / wf).exists())

# ── 10. No task depends on a non-existent task ID ────────────────────────────
id_set = set(ids)
for t in tasks:
    for dep in t.get("depends_on", []):
        check(f"Task {t.get('id')} dep {dep} exists",
              dep in id_set, f"task {dep} not found")

# ── Print results ─────────────────────────────────────────────────────────────
print("\n=== Drift Check — Repo 06: Autonomous Video Intelligence ===\n")
for r in results:
    print(r)
total  = len(results)
passed = total - len(errors)
print(f"\n{'='*60}")
print(f"  {passed}/{total} checks passed")
if errors:
    print(f"\n  FAILED checks:")
    for e in errors:
        print(f"    • {e}")
    print()
    sys.exit(1)
else:
    print(f"\n  ALL CHECKS PASSED — safe to proceed to code build.\n")
    sys.exit(0)

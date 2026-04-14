"""
Display functions for eval results.

Separated from the runner so you can swap display formats
without touching execution logic.
"""


def print_summary(results):
    """Print formatted eval results with per-category breakdown."""
    config = results["config"]
    print(f"\n{'=' * 64}")
    print(f"  EVAL RESULTS: {config['num_tasks']} tasks, {config['num_runs']} run(s)")
    if config.get("model"):
        print(f"  Model: {config['model']}")
    print(f"{'=' * 64}\n")

    for run_idx, run in enumerate(results["runs"]):
        if config["num_runs"] > 1:
            print(f"--- Run {run_idx + 1} ---")
        passed = sum(1 for r in run if r["passed"])
        total = len(run)
        pct = passed / total * 100 if total else 0
        print(f"  Overall: {passed}/{total} passed ({pct:.0f}%)\n")

        # Per-category breakdown
        categories = {}
        for r in run:
            cat = r.get("category", "uncategorized")
            categories.setdefault(cat, {"passed": 0, "total": 0})
            categories[cat]["total"] += 1
            if r["passed"]:
                categories[cat]["passed"] += 1
        if len(categories) > 1:
            print("  By category:")
            for cat, c in sorted(categories.items()):
                cat_pct = c["passed"] / c["total"] * 100 if c["total"] else 0
                print(f"    {cat}: {c['passed']}/{c['total']} ({cat_pct:.0f}%)")
            print()

        # Per-task detail
        print("  Tasks:")
        for r in run:
            mark = "PASS" if r["passed"] else "FAIL"
            icon = "+" if r["passed"] else "x"
            print(f"    [{icon}] {mark}  {r['task_id']}: {r['task_description']}")
            for g in r.get("grades", []):
                grade_icon = "+" if g["score"] == 1.0 else "-"
                print(f"         {grade_icon} {g['type']}: {g['reason'][:120]}")
            if r.get("error"):
                print(f"         ! Error: {r['error'][:200]}")

        # Aggregate metrics
        ok = [r for r in run if not r.get("error")]
        if ok:
            avg_time = sum(r["metrics"]["time"] for r in ok) / len(ok)
            avg_tools = sum(r["metrics"]["tool_calls"] for r in ok) / len(ok)
            avg_turns = sum(r["metrics"]["turns"] for r in ok) / len(ok)
            total_in = sum(r["metrics"]["input_tokens"] for r in ok)
            total_out = sum(r["metrics"]["output_tokens"] for r in ok)
            print(f"\n  Metrics (avg): {avg_time:.2f}s, {avg_tools:.1f} tool calls, {avg_turns:.1f} turns")
            print(f"  Tokens: {total_in:,} in, {total_out:,} out")
        print()


def inspect_task(results, task_id, run_index=0):
    """Print detailed results for a specific task including transcript."""
    run = results["runs"][run_index]
    r = next((r for r in run if r["task_id"] == task_id), None)
    if r is None:
        print(f"Task '{task_id}' not found.")
        return

    mark = "PASS" if r["passed"] else "FAIL"
    print(f"\n{'=' * 64}")
    print(f"  [{mark}] {r['task_id']}: {r['task_description']}")
    print(f"{'=' * 64}")
    print(f"  Query: {r['query']}")
    print(f"  Response: {r.get('final_text', 'N/A')}\n")

    if r.get("error"):
        print(f"  ERROR:\n  {r['error']}")
        return

    print("  Grades:")
    for g in r["grades"]:
        icon = "+" if g["score"] == 1.0 else "-"
        print(f"    {icon} {g['type']}: {g['reason']}")

    print(f"\n  Metrics: {r['metrics']}")

    print("\n  Transcript:")
    for item in r.get("transcript", []):
        if isinstance(item, dict):
            t = item.get("type", "?")
            if t == "text":
                print(f"    [text] {item.get('text', '')[:300]}")
            elif t == "tool_use":
                print(f"    [tool_use] {item.get('name', '?')}({item.get('input', {})})")
            elif t == "tool_result":
                print(f"    [tool_result] {str(item.get('content', ''))[:200]}")
            else:
                print(f"    [{t}] {str(item)[:200]}")
        else:
            print(f"    {str(item)[:200]}")
    print()


def print_coverage(results, bug_categories=None):
    """Print which bug categories the eval suite detected.

    Used in Round 1 debrief to show diagnostic coverage.
    bug_categories maps category names to descriptions.
    """
    if bug_categories is None:
        bug_categories = {
            "system_prompt": "Vague system prompt (no shopping context)",
            "tool_specs": "Underspecified tool descriptions (no product list, no format guidance)",
            "error_handling": "No error handling (crashes on missing products, bad inputs)",
        }

    run = results["runs"][0]
    failed_categories = set()
    for r in run:
        if not r["passed"]:
            cat = r.get("category", "uncategorized")
            failed_categories.add(cat)

    print(f"\n{'=' * 64}")
    print("  DIAGNOSTIC COVERAGE")
    print(f"{'=' * 64}\n")
    for bug_cat, description in bug_categories.items():
        found = bug_cat in failed_categories
        icon = "+" if found else " "
        status = "CAUGHT" if found else "MISSED"
        print(f"  [{icon}] {status}: {description}")
        if found:
            matching = [r for r in run if r.get("category") == bug_cat and not r["passed"]]
            for r in matching:
                print(f"       Task '{r['task_id']}' exposed this")
    print()

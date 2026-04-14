"""
Eval runner — orchestrates task execution, transcript parsing, and grading.

Usage:
    from eval.runner import run_eval
    results = run_eval(agent_fn, tasks)

The runner doesn't print anything. It returns structured data.
Use eval.printer for display.
"""

import json
import os
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed

from anthropic.types import ToolUseBlock, TextBlock

from eval.graders import GRADER_REGISTRY


def parse_transcript(messages):
    """Extract final_text and tool_calls from raw agent transcript."""
    final_text, tool_calls = "", []
    for msg in messages:
        if msg["role"] != "assistant":
            continue
        for block in msg["content"]:
            if isinstance(block, TextBlock):
                final_text = block.text
            elif isinstance(block, ToolUseBlock):
                tool_calls.append({
                    "name": block.name,
                    "arguments": block.input,
                    "id": block.id,
                })
    # Match tool results back to calls
    for msg in messages:
        if msg["role"] != "user" or not isinstance(msg["content"], list):
            continue
        for item in msg["content"]:
            if isinstance(item, dict) and item.get("type") == "tool_result":
                for call in tool_calls:
                    if call["id"] == item["tool_use_id"]:
                        call["result"] = item.get("content", "")
                        break
    return {"final_text": final_text, "tool_calls": tool_calls, "messages": messages}


def run_single_task(agent_fn, task, model=None):
    """Run one task, apply graders, return result with grades and metrics."""
    start = time.time()
    try:
        raw = agent_fn(task["query"], eval_mode=True, model=model)
    except Exception:
        return {
            "task_id": task["id"],
            "task_description": task.get("description", ""),
            "query": task["query"],
            "category": task.get("category", ""),
            "error": traceback.format_exc(),
            "passed": False,
            "grades": [],
            "metrics": {"time": round(time.time() - start, 3)},
        }

    elapsed = time.time() - start
    result = parse_transcript(raw["messages"])
    usage = raw.get("usage", {})
    turns = sum(1 for m in raw["messages"] if m["role"] == "assistant")
    metrics = {
        "time": round(elapsed, 3),
        "tool_calls": len(result["tool_calls"]),
        "turns": turns,
        "input_tokens": usage.get("input_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
    }

    grades = []
    context = {"query": task["query"], "task_id": task["id"], "model": model}
    for grader in task.get("graders", []):
        grader_fn = GRADER_REGISTRY.get(grader["type"])
        if grader_fn is None:
            grades.append({
                "type": grader["type"],
                "check": None,
                "score": 0.0,
                "reason": f"Unknown grader: {grader['type']}",
            })
            continue
        for check in grader.get("checks", []):
            grade = grader_fn(result, check, context)
            grades.append({
                "type": grader["type"],
                "check": check,
                "score": grade["score"],
                "reason": grade["reason"],
            })

    passed = all(g["score"] == 1.0 for g in grades) if grades else False

    return {
        "task_id": task["id"],
        "task_description": task.get("description", ""),
        "query": task["query"],
        "category": task.get("category", ""),
        "passed": passed,
        "grades": grades,
        "metrics": metrics,
        "final_text": result["final_text"],
        "transcript": [
            block.model_dump() if hasattr(block, "model_dump") else block
            for msg in raw["messages"]
            for block in (msg["content"] if isinstance(msg["content"], list) else [msg["content"]])
        ],
    }


def run_eval(agent_fn, tasks, model=None, num_runs=1, max_workers=5):
    """Run the full eval suite.

    Args:
        agent_fn: Callable with signature (prompt, eval_mode=True, model=None).
        tasks: List of task dicts.
        model: Optional model override.
        num_runs: Number of times to run the full suite (for baseline stability).
        max_workers: Thread pool size for concurrent task execution.

    Returns:
        Dict with 'runs' (list of run results) and 'config' metadata.
    """
    all_runs = []
    for run_idx in range(num_runs):
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(run_single_task, agent_fn, t, model): t for t in tasks}
            run_results = [f.result() for f in as_completed(futures)]
        # Restore original task order
        task_order = {t["id"]: i for i, t in enumerate(tasks)}
        run_results.sort(key=lambda r: task_order.get(r["task_id"], 999))
        all_runs.append(run_results)
    return {
        "runs": all_runs,
        "config": {"model": model, "num_runs": num_runs, "num_tasks": len(tasks)},
    }


def save_results(results, directory="results"):
    """Save eval results to a timestamped JSON file."""
    os.makedirs(directory, exist_ok=True)
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    model_name = results["config"].get("model") or "default"
    model_short = model_name.split("-")[1] if "-" in str(model_name) else model_name
    filename = f"{directory}/eval_{model_short}_{timestamp}.json"
    with open(filename, "w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"Results saved to {filename}")
    return filename

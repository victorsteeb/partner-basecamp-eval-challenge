# Eval Challenge

Build evals. Find bugs. Fix the agent.

## Setup

```bash
pip install anthropic
export ANTHROPIC_API_KEY="your-key-here"
```

## Project Structure

```
agent/boutique.py      — the agent you're evaluating
eval/                  — eval framework (runner, graders, display)
tasks/round1.py        — your eval tasks go here
run_eval.py            — run everything from here
```

## Quick Start

Talk to the agent:
```bash
python run_eval.py chat boutique
```

Run your eval:
```bash
python run_eval.py round1
```

Inspect a failing task:
```bash
python run_eval.py inspect round1 price_jeans
```

## Writing Eval Tasks

Open `tasks/round1.py`. Each task is a Python dict:

```python
{
    "id": "my_task",
    "description": "What this tests",
    "query": "What gets sent to the agent",
    "category": "failure_type",
    "graders": [
        {"type": "response_contains", "checks": ["expected text"]},
        {"type": "tool_use", "checks": [{"tool_name": "get_product"}]},
    ],
}
```

**Grader types:**

| Type | What it checks | Check format |
|------|---------------|-------------|
| `response_contains` | Response includes text | `"49.99"` |
| `response_not_contains` | Response excludes text | `"Error:"` |
| `response_numeric` | Response has a number | `49.99` or `{"value": 49.99, "tolerance": 0.1}` |
| `tool_use` | Tool was called | `{"tool_name": "get_product", "arguments": {"product": "jeans"}}` |
| `no_error` | No error signals | _(no check needed)_ |
| `llm_judge` | Claude evaluates | `"criterion to judge against"` |

## Commands

| Command | What it does |
|---------|-------------|
| `python run_eval.py round1` | Run your Round 1 eval suite |
| `python run_eval.py round1 --runs 5` | Run 5 times for stability |
| `python run_eval.py round3` | Run Round 3 eval suite |
| `python run_eval.py chat boutique` | Chat with the shopping agent |
| `python run_eval.py chat traveldesk` | Chat with the scheduling agent |
| `python run_eval.py inspect round1 <task_id>` | Deep-dive on one task |

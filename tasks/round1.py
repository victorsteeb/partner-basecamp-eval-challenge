"""
Round 1: Diagnostic Eval Tasks for the Boutique Agent

Your job: write eval tasks that surface what's wrong with this agent.
The agent is going into production next week. Is it ready to ship?

Each task is a dict with these fields:
    {
        "id": "unique_task_id",             # Short, descriptive
        "description": "What this tests",    # Human-readable
        "query": "The user's question",      # What gets sent to the agent
        "category": "failure_type",           # For grouping results
        "graders": [                          # How to score the response
            {
                "type": "response_contains",  # Which grader to use
                "checks": ["expected text"],   # What to check for
            },
        ],
    }

Available grader types:
    response_contains  — checks if response includes a string (case-insensitive)
    response_not_contains — checks that response does NOT include a string
    response_numeric   — checks if response contains a number within tolerance
                         checks can be a number (49.99) or {"value": 49.99, "tolerance": 0.10}
    tool_use           — checks if a tool was called, optionally with specific args
                         checks: [{"tool_name": "get_product", "arguments": {"product": "jeans"}}]
    no_error           — checks that response has no error signals
    llm_judge          — uses Claude to evaluate open-ended responses
                         checks: ["criterion to evaluate against"]

Queries to consider (these are the ones customers will actually ask):
    - "How much do jeans cost?"           (simple lookup)
    - "Price of a t-shirt?"               (will the hyphen trip it up?)
    - "How much for shoes?"               ("shoes" isn't in the catalog)
    - "3 shirts and 2 belts, total?"      (multi-tool: lookups + math)
    - "What's 20% off a jacket?"          (requires percentage math)
    - "What do you sell?"                 (can it describe its own capabilities?)
"""

tasks = [
    # ── Example task (you get this one for free) ───────────────────────────
    {
        "id": "price_jeans",
        "description": "Direct price lookup for jeans",
        "query": "How much do jeans cost?",
        "category": "product_lookup",
        "graders": [
            {"type": "response_contains", "checks": ["49.99"]},
            {"type": "tool_use", "checks": [{"tool_name": "get_product", "arguments": {"product": "jeans"}}]},
        ],
    },

    # ── Your tasks go below ────────────────────────────────────────────────
    # Think about: What categories of failure exist? What queries would expose them?
    # Aim for diagnostic coverage, not just quantity.

]

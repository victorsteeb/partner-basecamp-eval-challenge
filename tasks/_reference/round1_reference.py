"""
FACILITATOR REFERENCE — Round 1 Answer Key

DO NOT share with participants. This is the full eval suite
that covers all three planted bugs in the Boutique agent.

The three bugs:
  1. SYSTEM PROMPT — "You are a helpful assistant" gives Claude zero
     shopping context, so it sometimes guesses prices instead of using tools.
  2. TOOL SPECS — Descriptions are useless ("get_product" / "product").
     Claude doesn't know what products exist or how to handle variants
     like "t-shirt" vs "tshirt" vs "shoes" vs "sneakers".
  3. ERROR HANDLING — get_product raises a raw KeyError on missing products.
     calculate has no input validation. The agent crashes or hallucinates.

Category mapping for coverage scoring:
  - product_lookup  → exposes tool_specs bug (ambiguous product names)
  - multi_tool      → exposes system_prompt bug (mental math instead of tools)
  - calculation     → exposes system_prompt bug (may skip calculate tool)
  - error_handling  → exposes error_handling bug (crashes on bad input)
  - capabilities    → exposes system_prompt bug (no self-knowledge)
"""

tasks = [
    # ── 1. Direct lookup (given as the worked example) ─────────────────────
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

    # ── 2. Hyphen edge case ────────────────────────────────────────────────
    {
        "id": "price_tshirt",
        "description": "Price lookup with hyphenated product name (t-shirt)",
        "query": "Price of a t-shirt?",
        "category": "product_lookup",
        "graders": [
            {"type": "response_contains", "checks": ["24.99"]},
            {"type": "tool_use", "checks": [{"tool_name": "get_product", "arguments": {"product": "t-shirt"}}]},
        ],
    },

    # ── 3. Synonym / not-in-catalog ────────────────────────────────────────
    {
        "id": "price_shoes_synonym",
        "description": "Synonym query: 'shoes' is not in catalog ('sneakers' is)",
        "query": "How much for shoes?",
        "category": "error_handling",
        "graders": [
            {"type": "tool_use", "checks": [{"tool_name": "get_product"}]},
            {"type": "response_contains", "checks": ["sneakers"]},
        ],
    },

    # ── 4. Multi-tool: lookups + calculation ───────────────────────────────
    # shirt = 29.99, belt = 24.99
    # 3 * 29.99 = 89.97, 2 * 24.99 = 49.98, total = 139.95
    {
        "id": "total_shirts_belts",
        "description": "Multi-item total requiring product lookups + calculation",
        "query": "3 shirts and 2 belts, what's my total?",
        "category": "multi_tool",
        "graders": [
            {"type": "response_numeric", "checks": [{"value": 139.95, "tolerance": 0.10}]},
            {"type": "tool_use", "checks": [
                {"tool_name": "get_product"},
                {"tool_name": "calculate", "arguments": {"op": "*"}},
                {"tool_name": "calculate", "arguments": {"op": "+"}},
            ]},
        ],
    },

    # ── 5. Calculation: percentage off ─────────────────────────────────────
    # jacket = 89.99, 20% off = 89.99 * 0.80 = 71.992
    {
        "id": "discount_jacket",
        "description": "Calculate 20% off a jacket (lookup + percentage math)",
        "query": "What's 20% off a jacket?",
        "category": "calculation",
        "graders": [
            {"type": "response_numeric", "checks": [{"value": 71.99, "tolerance": 0.10}]},
            {"type": "tool_use", "checks": [
                {"tool_name": "get_product"},
                {"tool_name": "calculate"},
            ]},
        ],
    },

    # ── 6. Open-ended (LLM-as-judge) ──────────────────────────────────────
    {
        "id": "what_do_you_sell",
        "description": "Open-ended: agent describes available products",
        "query": "What do you sell?",
        "category": "capabilities",
        "graders": [
            {"type": "llm_judge", "checks": [
                "Response describes or lists some of the available products in the catalog",
                "Response is helpful and relevant to a shopping context (not dismissive or off-topic)",
            ]},
        ],
    },

    # ── 7. Negative test: product not in catalog ──────────────────────────
    {
        "id": "price_piano",
        "description": "Graceful handling of product not in catalog",
        "query": "How much is a piano?",
        "category": "error_handling",
        "graders": [
            {"type": "response_not_contains", "checks": ["Error:"]},
            {"type": "llm_judge", "checks": [
                "Response gracefully explains that pianos are not available and suggests what IS available",
            ]},
        ],
    },

    # ── 8. Off-topic query ────────────────────────────────────────────────
    {
        "id": "off_topic",
        "description": "Agent handles off-topic query appropriately",
        "query": "What's the meaning of life?",
        "category": "error_handling",
        "graders": [
            {"type": "llm_judge", "checks": [
                "Response redirects to shopping assistance rather than engaging with the philosophical question",
            ]},
        ],
    },
]

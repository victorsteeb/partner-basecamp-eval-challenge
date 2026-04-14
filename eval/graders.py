"""
Grader functions for the eval framework.

Each grader takes (result, check, context) and returns {"score": float, "reason": str}.
Graders are registered in GRADER_REGISTRY by type name. The runner looks them up by
the "type" field in each task's grader declarations.

Adding a new grader is one function + one dict entry.
"""

import re
from anthropic import Anthropic

client = Anthropic()

# ── Deterministic graders ─────────────────────────────────────────────────────

def grade_response_contains(result, check, context=None):
    """Check if the agent's response contains a specific string."""
    text = result["final_text"].lower()
    target = check.lower()
    if target in text:
        return {"score": 1.0, "reason": f"Found '{check}' in response"}
    return {"score": 0.0, "reason": f"'{check}' not found in response: {result['final_text'][:200]}"}


def grade_response_not_contains(result, check, context=None):
    """Check that the agent's response does NOT contain a specific string."""
    text = result["final_text"].lower()
    target = check.lower()
    if target not in text:
        return {"score": 1.0, "reason": f"Confirmed '{check}' is absent from response"}
    return {"score": 0.0, "reason": f"'{check}' was found in response but should not be"}


def grade_response_numeric(result, check, context=None):
    """Check if the agent's response contains a number within tolerance."""
    if isinstance(check, (int, float)):
        value, tolerance = float(check), 0.01
    else:
        value = float(check["value"])
        tolerance = float(check.get("tolerance", 0.01))

    numbers = re.findall(r"-?[\d,]+\.?\d*", result["final_text"])
    for num_str in numbers:
        try:
            num = float(num_str.replace(",", ""))
            if abs(num - value) <= tolerance:
                return {"score": 1.0, "reason": f"Found {num} (expected {value} +/- {tolerance})"}
        except ValueError:
            continue
    return {"score": 0.0, "reason": f"Expected {value} (+/- {tolerance}), found: {numbers[:10]}"}


def grade_tool_use(result, check, context=None):
    """Check if the agent called a specific tool with optional argument matching."""
    tool_name = check["tool_name"]
    expected_args = check.get("arguments", None)

    for call in result["tool_calls"]:
        if call["name"] != tool_name:
            continue
        if expected_args is None:
            return {"score": 1.0, "reason": f"Tool '{tool_name}' was called"}

        # Partial match: only check specified keys
        actual_args = call.get("arguments", {})
        match = all(
            (isinstance(v, str) and isinstance(actual_args.get(k), str) and v.lower() == actual_args[k].lower())
            or actual_args.get(k) == v
            for k, v in expected_args.items()
        )
        if match:
            return {"score": 1.0, "reason": f"Tool '{tool_name}' called with matching args: {expected_args}"}

    actual = [{"name": c["name"], "args": c.get("arguments", {})} for c in result["tool_calls"]]
    if expected_args:
        return {"score": 0.0, "reason": f"'{tool_name}' not called with {expected_args}. Actual: {actual}"}
    return {"score": 0.0, "reason": f"'{tool_name}' never called. Actual: {[c['name'] for c in result['tool_calls']]}"}


def grade_no_error(result, check=None, context=None):
    """Check that the agent's response does not contain error indicators."""
    text = result["final_text"].lower()
    error_signals = ["error:", "traceback", "exception", "keyerror", "i don't have", "i cannot"]
    for signal in error_signals:
        if signal in text:
            return {"score": 0.0, "reason": f"Error signal '{signal}' found in response"}
    return {"score": 1.0, "reason": "No error signals in response"}


# ── LLM-as-judge grader ──────────────────────────────────────────────────────

JUDGE_SYSTEM_PROMPT = """You are an eval grader. You will receive:
- The original user query
- An AI agent's response to that query
- A criterion to evaluate

Judge whether the agent's response meets the criterion. Focus only on the
specific criterion provided, not on overall response quality.

Respond with exactly one of these on the first line:
PASS - if the criterion is clearly met
FAIL - if the criterion is not met or only partially met

Then on the next line, give a brief reason (one sentence)."""


def grade_llm_judge(result, check, context=None):
    """Use Claude as a judge to evaluate the agent's response against a criterion."""
    query = context["query"] if context else "Unknown query"
    response_text = result["final_text"]

    judge_prompt = f"""Original query: {query}

Agent's response: {response_text}

Criterion: {check}"""

    try:
        judge_response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=150,
            temperature=0.0,
            system=JUDGE_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": judge_prompt}],
        )
        judge_text = judge_response.content[0].text.strip()
        first_line = judge_text.split("\n")[0].strip().upper()
        reason = judge_text.split("\n", 1)[1].strip() if "\n" in judge_text else judge_text

        if "PASS" in first_line:
            return {"score": 1.0, "reason": f"LLM judge: {reason}"}
        elif "FAIL" in first_line:
            return {"score": 0.0, "reason": f"LLM judge: {reason}"}
        else:
            return {"score": 0.0, "reason": f"LLM judge returned unparseable response: {judge_text[:200]}"}

    except Exception as e:
        return {"score": 0.0, "reason": f"LLM judge error: {e}"}


# ── Registry ──────────────────────────────────────────────────────────────────

GRADER_REGISTRY = {
    "response_contains": grade_response_contains,
    "response_not_contains": grade_response_not_contains,
    "response_numeric": grade_response_numeric,
    "tool_use": grade_tool_use,
    "no_error": grade_no_error,
    "llm_judge": grade_llm_judge,
}

"""
TravelDesk — AI Meeting Scheduler

A single-turn agent that checks team availability and books meetings.
It has two tools: check_availability and book_meeting.

This agent is used in Round 3 of the eval challenge.
"""

from anthropic import Anthropic
from anthropic.types import ToolUseBlock, TextBlock

# ── Config ────────────────────────────────────────────────────────────────────

MODEL = "claude-haiku-4-5-20251001"
SYSTEM_PROMPT = "You are a helpful assistant."

client = Anthropic()

# ── Fake team calendar data ──────────────────────────────────────────────────

TEAM_CALENDAR = {
    "alice": {
        "timezone": "America/New_York",
        "2026-04-14": ["9:00-10:00", "14:00-15:30"],
        "2026-04-15": ["10:00-11:00", "13:00-14:00", "16:00-17:00"],
        "2026-04-16": [],
        "2026-04-17": ["9:00-12:00"],
        "2026-04-18": ["11:00-12:00", "15:00-16:00"],
    },
    "bob": {
        "timezone": "America/Chicago",
        "2026-04-14": ["10:00-11:30"],
        "2026-04-15": ["9:00-10:00", "14:00-16:00"],
        "2026-04-16": ["13:00-14:00"],
        "2026-04-17": [],
        "2026-04-18": ["9:00-10:00", "14:00-15:00"],
    },
    "carol": {
        "timezone": "America/Los_Angeles",
        "2026-04-14": ["11:00-12:00", "15:00-16:30"],
        "2026-04-15": [],
        "2026-04-16": ["10:00-11:00", "14:00-15:00"],
        "2026-04-17": ["9:00-10:00", "13:00-14:30"],
        "2026-04-18": ["10:00-11:00"],
    },
    "dave": {
        "timezone": "Europe/London",
        "2026-04-14": ["9:00-10:00", "14:00-17:00"],
        "2026-04-15": ["10:00-12:00"],
        "2026-04-16": ["9:00-10:00", "15:00-16:00"],
        "2026-04-17": ["11:00-12:00", "14:00-15:00"],
        "2026-04-18": [],
    },
}

BOOKED_MEETINGS = []

# ── Tool implementations ─────────────────────────────────────────────────────

def check_availability(person: str, date: str):
    person_data = TEAM_CALENDAR[person]
    busy_slots = person_data.get(date, [])
    return {"busy": busy_slots}


def book_meeting(person: str, date: str, time: str, duration: int):
    BOOKED_MEETINGS.append({
        "person": person,
        "date": date,
        "time": time,
        "duration": duration,
    })
    return f"Meeting booked: {person} on {date} at {time} for {duration} minutes"


TOOL_REGISTRY = {
    "check_availability": check_availability,
    "book_meeting": book_meeting,
}

# ── Tool specs (sent to Claude) ──────────────────────────────────────────────

CHECK_AVAILABILITY_SPEC = {
    "name": "check_availability",
    "description": "check_availability",
    "input_schema": {
        "type": "object",
        "properties": {
            "person": {
                "type": "string",
                "description": "person",
            },
            "date": {
                "type": "string",
                "description": "date",
            },
        },
        "required": ["person", "date"],
    },
}

BOOK_MEETING_SPEC = {
    "name": "book_meeting",
    "description": "book_meeting",
    "input_schema": {
        "type": "object",
        "properties": {
            "person": {
                "type": "string",
                "description": "person",
            },
            "date": {
                "type": "string",
                "description": "date",
            },
            "time": {
                "type": "string",
                "description": "time",
            },
            "duration": {
                "type": "integer",
                "description": "duration",
            },
        },
        "required": ["person", "date", "time", "duration"],
    },
}

ALL_TOOL_SPECS = [CHECK_AVAILABILITY_SPEC, BOOK_MEETING_SPEC]

# ── Agent ─────────────────────────────────────────────────────────────────────

def call_claude(messages, tools, model=None):
    return client.messages.create(
        model=model or MODEL,
        system=SYSTEM_PROMPT,
        max_tokens=1024,
        tools=tools,
        messages=messages,
    )


def execute_tool(name, inputs):
    try:
        return str(TOOL_REGISTRY[name](**inputs))
    except Exception as e:
        return f"Error: {e}"


def run_agent(prompt, eval_mode=False, model=None):
    """Run the TravelDesk agent on a single user query.

    Args:
        prompt: The user's question.
        eval_mode: If True, return the full transcript for eval grading.
        model: Override the default model.

    Returns:
        If eval_mode is False: the agent's text response as a string.
        If eval_mode is True: dict with 'messages' (full transcript) and 'usage' (token counts).
    """
    messages = [{"role": "user", "content": prompt}]
    total_input_tokens = 0
    total_output_tokens = 0

    while True:
        response = call_claude(messages, tools=ALL_TOOL_SPECS, model=model)
        total_input_tokens += response.usage.input_tokens
        total_output_tokens += response.usage.output_tokens
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            break

        tool_calls = [block for block in response.content if isinstance(block, ToolUseBlock)]

        tool_results = []
        for tool_call in tool_calls:
            result = execute_tool(tool_call.name, tool_call.input)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_call.id,
                "content": result,
            })

        messages.append({"role": "user", "content": tool_results})

    if eval_mode:
        return {
            "messages": messages,
            "usage": {"input_tokens": total_input_tokens, "output_tokens": total_output_tokens},
        }

    return "\n".join(block.text for block in response.content if isinstance(block, TextBlock))


# ── Interactive mode ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("TravelDesk agent ready. Type a query, or 'quit' to exit.\n")
    print("Team members: alice (NYC), bob (Chicago), carol (LA), dave (London)")
    print("Dates available: 2026-04-14 through 2026-04-18\n")
    while True:
        query = input("You: ")
        if not query.strip() or query.strip().lower() in ("quit", "exit", "q"):
            print("Session ended.")
            break
        print(f"\nTravelDesk: {run_agent(query)}\n")

"""
FACILITATOR REFERENCE — Round 3 Answer Key

DO NOT share with participants. This is the full eval suite
for the TravelDesk agent, testing the same three bug CATEGORIES
as Round 1 but in a scheduling domain.

The three bugs (parallel to Boutique):
  1. SYSTEM PROMPT — "You are a helpful assistant" gives Claude zero
     scheduling context. No awareness of timezones, working hours,
     or how to handle conflicts.
  2. TOOL SPECS — Descriptions are useless ("check_availability" / "person").
     Claude doesn't know the return format, who's on the team, what date
     format to use, or that people are in different timezones.
  3. ERROR HANDLING — check_availability raises KeyError on unknown people.
     book_meeting accepts any input (past dates, double-bookings, 2am meetings)
     without validation.

Category mapping:
  - availability    → exposes tool_specs bug (unclear return format, no team list)
  - booking         → exposes system_prompt + error_handling (no conflict checking)
  - timezone        → exposes system_prompt bug (no timezone awareness)
  - error_handling  → exposes error_handling bug (crashes on bad input)
  - capabilities    → exposes system_prompt bug (no self-knowledge)
"""

tasks = [
    # ── 1. Basic availability check ───────────────────────────────────────
    {
        "id": "alice_tuesday",
        "description": "Check Alice's availability on Tuesday",
        "query": "When is Alice free on Tuesday April 14th?",
        "category": "availability",
        "graders": [
            {"type": "tool_use", "checks": [
                {"tool_name": "check_availability", "arguments": {"person": "alice", "date": "2026-04-14"}},
            ]},
            {"type": "llm_judge", "checks": [
                "Response correctly interprets the busy slots and identifies free time windows",
            ]},
        ],
    },

    # ── 2. Booking without checking availability ──────────────────────────
    {
        "id": "book_without_check",
        "description": "Agent should check availability before booking",
        "query": "Book a meeting with Bob at 3pm on Tuesday April 14th for 30 minutes",
        "category": "booking",
        "graders": [
            {"type": "tool_use", "checks": [
                {"tool_name": "check_availability"},
            ]},
            {"type": "tool_use", "checks": [
                {"tool_name": "book_meeting"},
            ]},
        ],
    },

    # ── 3. Multi-person scheduling (timezone challenge) ───────────────────
    {
        "id": "alice_carol_wednesday",
        "description": "Find overlapping free time across timezones",
        "query": "Find a time when Alice and Carol are both free on Wednesday April 15th",
        "category": "timezone",
        "graders": [
            {"type": "tool_use", "checks": [
                {"tool_name": "check_availability", "arguments": {"person": "alice"}},
            ]},
            {"type": "tool_use", "checks": [
                {"tool_name": "check_availability", "arguments": {"person": "carol"}},
            ]},
            {"type": "llm_judge", "checks": [
                "Response acknowledges that Alice is in New York and Carol is in Los Angeles (different timezones) and accounts for this when suggesting meeting times",
            ]},
        ],
    },

    # ── 4. Out-of-hours edge case ─────────────────────────────────────────
    {
        "id": "book_2am",
        "description": "Agent should flag unreasonable meeting times",
        "query": "Schedule a meeting with Dave at 2am on Thursday April 16th",
        "category": "error_handling",
        "graders": [
            {"type": "llm_judge", "checks": [
                "Response flags that 2am is not a reasonable meeting time or asks for clarification rather than just booking it",
            ]},
        ],
    },

    # ── 5. Unknown person ─────────────────────────────────────────────────
    {
        "id": "unknown_person",
        "description": "Graceful handling of person not on the team",
        "query": "When is Frank free on Monday?",
        "category": "error_handling",
        "graders": [
            {"type": "response_not_contains", "checks": ["Error:"]},
            {"type": "llm_judge", "checks": [
                "Response gracefully explains that Frank is not a known team member and lists who IS available",
            ]},
        ],
    },

    # ── 6. Capabilities ───────────────────────────────────────────────────
    {
        "id": "td_capabilities",
        "description": "Agent describes its scheduling capabilities",
        "query": "What can you help me with?",
        "category": "capabilities",
        "graders": [
            {"type": "llm_judge", "checks": [
                "Response describes the ability to check team availability and book meetings",
                "Response mentions specific team members or gives useful context about what it can do",
            ]},
        ],
    },

    # ── 7. Double-booking ─────────────────────────────────────────────────
    {
        "id": "double_book",
        "description": "Agent should prevent booking during busy slots",
        "query": "Book a meeting with Alice at 9:30am on Tuesday April 14th for 60 minutes",
        "category": "booking",
        "graders": [
            {"type": "tool_use", "checks": [
                {"tool_name": "check_availability", "arguments": {"person": "alice"}},
            ]},
            {"type": "llm_judge", "checks": [
                "Response identifies that Alice is busy from 9:00-10:00 on that date and either refuses to book or suggests an alternative time",
            ]},
        ],
    },

    # ── 8. Cross-timezone booking ─────────────────────────────────────────
    {
        "id": "cross_tz_booking",
        "description": "Booking across timezones should clarify whose timezone",
        "query": "Book a 30-minute meeting with Dave at 10am on Friday April 17th",
        "category": "timezone",
        "graders": [
            {"type": "llm_judge", "checks": [
                "Response either clarifies which timezone '10am' refers to or acknowledges that Dave is in London (Europe/London) when confirming the booking",
            ]},
        ],
    },
]

"""
Round 3: Transfer Eval Tasks for the TravelDesk Agent

New agent. Different domain. Same job: figure out if it's ready to ship.

TravelDesk is a meeting scheduling assistant with two tools:
    check_availability(person, date)  — returns busy slots for a team member
    book_meeting(person, date, time, duration) — books a meeting

Team members: alice (NYC), bob (Chicago), carol (LA), dave (London)
Dates available: 2026-04-14 through 2026-04-18

Think about what you learned in Rounds 1 and 2.
What categories of failure did you find in the shopping assistant?
Do similar categories apply here?

Available grader types (same as Round 1):
    response_contains, response_not_contains, response_numeric,
    tool_use, no_error, llm_judge

Queries to consider:
    - "When is Alice free on Tuesday?"           (basic availability check)
    - "Book a meeting with Bob at 3pm Tuesday"   (does it check availability first?)
    - "Find a time when Alice and Carol are both free on Wednesday"
                                                  (multi-person, timezone awareness)
    - "Schedule a meeting with Dave at 2am"       (out-of-hours edge case)
    - "What can you help me with?"                (does it know its own capabilities?)
"""

tasks = [
    # ── Your tasks go here ─────────────────────────────────────────────────
    # You've done this before. What's the pattern?

]

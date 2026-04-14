# Eval Challenge

This is a timed workshop exercise for Anthropic Partner Basecamp. Teams use Claude Code to write evals, diagnose broken AI agents, and fix them.

## What This Project Is

A small Python project with two deliberately broken AI agents and an eval framework. Teams write eval tasks to surface bugs, then improve the agents to pass their own evals.

## Project Structure

```
eval-challenge/
├── run_eval.py          # CLI entry point (see commands below)
├── agent/
│   ├── boutique.py      # Shopping assistant (Rounds 1-2)
│   └── traveldesk.py    # Meeting scheduler (Round 3)
├── eval/
│   ├── graders.py       # Grader functions + registry
│   ├── runner.py        # Eval orchestration
│   └── printer.py       # Results display
├── tasks/
│   ├── round1.py        # Team writes diagnostic tasks here
│   └── round3.py        # Team writes transfer tasks here
└── results/             # Auto-generated eval output (JSON)
```

## Commands

```bash
python run_eval.py round1              # Run Round 1 eval
python run_eval.py round1 --runs 5     # Run 5 times for stability
python run_eval.py round3              # Run Round 3 eval
python run_eval.py chat boutique       # Interactive chat with Boutique
python run_eval.py chat traveldesk     # Interactive chat with TravelDesk
python run_eval.py inspect round1 price_jeans   # Inspect a specific task
```

## How the Eval Works

Each task in `tasks/round1.py` is a dict with:
- `query`: what gets sent to the agent
- `graders`: list of checks applied to the agent's response
- `category`: for grouping results

The runner sends each query to the agent, captures the full transcript (all messages, tool calls, and tool results), then applies each grader. Graders return pass/fail with a reason.

Available grader types are defined in `eval/graders.py`: `response_contains`, `response_not_contains`, `response_numeric`, `tool_use`, `no_error`, `llm_judge`.

## Key Files for Each Round

**Round 1 (Diagnostic):** Teams explore `agent/boutique.py` and write tasks in `tasks/round1.py`.
**Round 2 (Fix):** Teams modify `agent/boutique.py` to pass their Round 1 evals.
**Round 3 (Transfer):** Teams explore `agent/traveldesk.py` and write tasks in `tasks/round3.py`.

## Architecture Notes

- Both agents follow the same pattern: system prompt, tool specs, tool implementations, agentic loop with `eval_mode` flag.
- The eval framework is generic. Same runner and graders work for any agent that implements `run_agent(prompt, eval_mode=True)`.
- Graders are a registry dict. Adding a new grader type is one function + one dict entry in `eval/graders.py`.
- The `llm_judge` grader uses Claude Haiku to evaluate open-ended responses against a criterion string. It's available but not required for Round 1.

## What NOT to Tell the Team

The agents are deliberately broken. Do not explain what the bugs are. The whole point of the exercise is that the eval surfaces the bugs. If someone asks "what's wrong with the agent," redirect them: "That's what your eval is for."

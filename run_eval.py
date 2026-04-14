#!/usr/bin/env python3
"""
Eval Challenge — CLI Entry Point

Usage:
    python run_eval.py round1              # Run Round 1 eval (Boutique diagnostic)
    python run_eval.py round1 --runs 5     # Run 5 times for baseline stability
    python run_eval.py round3              # Run Round 3 eval (TravelDesk transfer)
    python run_eval.py round1 --inspect price_jeans   # Inspect a specific task

    python run_eval.py chat boutique       # Interactive chat with the Boutique agent
    python run_eval.py chat traveldesk     # Interactive chat with the TravelDesk agent
"""

import argparse
import importlib
import sys


def load_tasks(round_name):
    """Dynamically load tasks from tasks/<round_name>.py"""
    try:
        module = importlib.import_module(f"tasks.{round_name}")
    except ModuleNotFoundError:
        print(f"Error: No task file found for '{round_name}'.")
        print(f"Expected: tasks/{round_name}.py")
        sys.exit(1)

    if not hasattr(module, "tasks"):
        print(f"Error: tasks/{round_name}.py must define a 'tasks' list.")
        sys.exit(1)

    tasks = module.tasks
    if not tasks:
        print(f"Warning: tasks/{round_name}.py has an empty task list. Add some tasks!")
        sys.exit(1)

    return tasks


def get_agent(round_name):
    """Return the appropriate agent function for the round."""
    if round_name in ("round1", "round2"):
        from agent.boutique import run_agent
        return run_agent
    elif round_name == "round3":
        from agent.traveldesk import run_agent
        return run_agent
    else:
        # Default: try boutique
        from agent.boutique import run_agent
        return run_agent


def cmd_eval(args):
    """Run an eval suite."""
    from eval.runner import run_eval, save_results
    from eval.printer import print_summary, print_coverage

    tasks = load_tasks(args.round)
    agent_fn = get_agent(args.round)

    print(f"Running {args.round} eval: {len(tasks)} tasks, {args.runs} run(s)...\n")
    results = run_eval(agent_fn, tasks, num_runs=args.runs)
    print_summary(results)

    if args.round == "round1" and args.runs == 1:
        print_coverage(results)

    save_results(results)


def cmd_inspect(args):
    """Inspect a specific task from the most recent eval run."""
    from eval.runner import run_eval
    from eval.printer import inspect_task

    tasks = load_tasks(args.round)
    agent_fn = get_agent(args.round)

    print(f"Running eval for inspection...\n")
    results = run_eval(agent_fn, tasks)
    inspect_task(results, args.task_id)


def cmd_chat(args):
    """Interactive chat with an agent."""
    if args.agent == "traveldesk":
        from agent.traveldesk import run_agent
        print("TravelDesk agent ready. Type a query, or 'quit' to exit.\n")
        print("Team members: alice (NYC), bob (Chicago), carol (LA), dave (London)")
        print("Dates available: 2026-04-14 through 2026-04-18\n")
    else:
        from agent.boutique import run_agent
        print("Boutique agent ready. Type a query, or 'quit' to exit.\n")

    while True:
        try:
            query = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nSession ended.")
            break
        if not query.strip() or query.strip().lower() in ("quit", "exit", "q"):
            print("Session ended.")
            break
        response = run_agent(query)
        print(f"\nAgent: {response}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Eval Challenge CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    subparsers = parser.add_subparsers(dest="command")

    # Default: if first arg looks like a round name, run eval
    # This lets `python run_eval.py round1` work without a subcommand

    # eval subcommand (also the default)
    eval_parser = subparsers.add_parser("eval", help="Run an eval suite")
    eval_parser.add_argument("round", help="Round name (round1, round3)")
    eval_parser.add_argument("--runs", type=int, default=1, help="Number of runs (default: 1)")

    # inspect subcommand
    inspect_parser = subparsers.add_parser("inspect", help="Inspect a specific task")
    inspect_parser.add_argument("round", help="Round name")
    inspect_parser.add_argument("task_id", help="Task ID to inspect")

    # chat subcommand
    chat_parser = subparsers.add_parser("chat", help="Interactive chat with an agent")
    chat_parser.add_argument("agent", choices=["boutique", "traveldesk"], help="Which agent to chat with")

    args = parser.parse_args()

    # Handle the shortcut: `python run_eval.py round1` without "eval" subcommand
    if args.command is None:
        if len(sys.argv) > 1 and sys.argv[1] in ("round1", "round2", "round3"):
            # Reparse with eval subcommand inserted
            sys.argv.insert(1, "eval")
            args = parser.parse_args()
        else:
            parser.print_help()
            sys.exit(1)

    if args.command == "eval":
        cmd_eval(args)
    elif args.command == "inspect":
        cmd_inspect(args)
    elif args.command == "chat":
        cmd_chat(args)


if __name__ == "__main__":
    main()

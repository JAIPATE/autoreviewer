"""Build Doctor: turns a failing CI log into a plain-English triage comment on the PR."""
import json
import os
import sys

from scripts.analysis import extract_failures
from scripts.llm import ask_llm, post_pr_comment

SYSTEM = (
    "You are a CI build doctor. Given failure lines from a CI log, explain in plain English "
    "what broke, the most likely root cause, and propose a minimal fix as a short diff. "
    "Keep it under 200 words."
)


def main() -> int:
    log_path = sys.argv[1] if len(sys.argv) > 1 else "ci.log"
    with open(log_path, errors="replace") as fh:
        failures = extract_failures(fh.read())
    if not failures:
        print("No failure lines found.")
        return 0

    if os.getenv("ANTHROPIC_API_KEY"):
        triage = ask_llm(SYSTEM, f"CI failure lines:\n\n{failures}")
    else:
        triage = f"No API key configured. Raw failure lines:\n\n```\n{failures}\n```"

    event_path = os.getenv("GITHUB_EVENT_PATH")
    pr_number = None
    if event_path:
        with open(event_path) as fh:
            pr_number = json.load(fh).get("pull_request", {}).get("number")
    if pr_number:
        post_pr_comment(os.environ["GITHUB_REPOSITORY"], pr_number, f"## Build Doctor\n\n{triage}")
    print(triage)
    return 0


if __name__ == "__main__":
    sys.exit(main())

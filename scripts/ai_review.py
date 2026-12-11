"""AI PR Reviewer: reads the PR diff, asks an LLM for a review, posts it as a PR comment."""
import json
import os
import sys

from scripts.analysis import heuristic_review
from scripts.llm import ask_llm, get_pr_diff, post_pr_comment

SYSTEM = (
    "You are a senior engineer reviewing a pull request diff. Report only real issues: "
    "bugs, missing boundary/null validation, security problems, and readability. "
    "Be concise, use a bullet list with file names, and suggest fixes as short code diffs "
    "where helpful. If the diff looks good, say so briefly."
)
MAX_DIFF_CHARS = 30000


def main() -> int:
    with open(os.environ["GITHUB_EVENT_PATH"]) as fh:
        pr_number = json.load(fh)["pull_request"]["number"]
    repo = os.environ["GITHUB_REPOSITORY"]
    diff = get_pr_diff(repo, pr_number)[:MAX_DIFF_CHARS]

    findings = heuristic_review(diff)
    if os.getenv("ANTHROPIC_API_KEY"):
        review = ask_llm(SYSTEM, f"Review this pull request diff:\n\n```diff\n{diff}\n```")
        header = "## AutoReviewer (AI)"
    else:
        review = "\n".join(f"- {f}" for f in findings) or "No rule-based issues found."
        header = "## AutoReviewer (rule-based fallback, no API key configured)"

    post_pr_comment(repo, pr_number, f"{header}\n\n{review}")
    print(review)
    # Hard-fail the gate only on committed secrets; AI feedback is advisory.
    return 1 if any("possible" in f and "committed" in f for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())

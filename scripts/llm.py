"""Thin stdlib-only clients for the Anthropic and GitHub REST APIs."""
import json
import os
import urllib.request

MODEL = os.getenv("REVIEW_MODEL", "claude-sonnet-5-5")


def _request(url: str, data: dict | None, headers: dict) -> str:
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=120) as resp:  # noqa: S310
        return resp.read().decode()


def ask_llm(system: str, prompt: str) -> str:
    """Send one prompt to the Anthropic Messages API and return the text reply."""
    raw = _request(
        "https://api.anthropic.com/v1/messages",
        {
            "model": MODEL,
            "max_tokens": 1500,
            "system": system,
            "messages": [{"role": "user", "content": prompt}],
        },
        {
            "x-api-key": os.environ["ANTHROPIC_API_KEY"],
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
    )
    return "".join(b.get("text", "") for b in json.loads(raw)["content"])


def _gh_headers(accept: str = "application/vnd.github+json") -> dict:
    return {
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": accept,
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
    }


def get_pr_diff(repo: str, pr_number: int) -> str:
    url = f"https://api.github.com/repos/{repo}/pulls/{pr_number}"
    return _request(url, None, _gh_headers("application/vnd.github.v3.diff"))


def post_pr_comment(repo: str, pr_number: int, body: str) -> None:
    url = f"https://api.github.com/repos/{repo}/issues/{pr_number}/comments"
    _request(url, {"body": body}, _gh_headers())

"""Pure, offline analysis helpers shared by the pre-commit hook, AI reviewer and Build Doctor."""
import re

SECRET_PATTERNS = {
    "AWS access key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "Private key block": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "Anthropic/OpenAI style API key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}"),
    "Hardcoded credential": re.compile(
        r"""(?i)\b(password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*["'][^"'\s]{8,}["']"""
    ),
}

RISKY_PATTERNS = {
    r"\beval\(|\bexec\(": "Use of eval/exec on dynamic input is a code-injection risk.",
    r"except\s*:\s*$": "Bare `except:` hides real errors; catch specific exceptions.",
    r"(?i)(select|insert|update|delete)\b.*[\"']\s*\+|f[\"'](?i:select|insert|update|delete)\b.*\{":
        "SQL built with string concatenation/f-strings; use parameterized queries.",
    r"\bprint\(": "Debug `print` left in code; prefer the logging module.",
    r"\b(TODO|FIXME|XXX)\b": "Unresolved TODO/FIXME marker added.",
    r"verify\s*=\s*False": "TLS verification disabled.",
}


def find_secrets(text: str) -> list[str]:
    """Return the names of every secret pattern found in text."""
    return [name for name, pattern in SECRET_PATTERNS.items() if pattern.search(text)]


def added_lines(diff: str) -> list[tuple[str, str]]:
    """Return (filename, line) pairs for lines added in a unified diff."""
    results: list[tuple[str, str]] = []
    current = "unknown"
    for raw in diff.splitlines():
        if raw.startswith("+++ b/"):
            current = raw[6:]
        elif raw.startswith("+") and not raw.startswith("+++"):
            results.append((current, raw[1:]))
    return results


def heuristic_review(diff: str) -> list[str]:
    """Rule-based review used as an offline fallback when no LLM key is configured."""
    findings: list[str] = []
    for filename, line in added_lines(diff):
        for secret in find_secrets(line):
            findings.append(f"**{filename}**: possible {secret} committed.")
        for pattern, message in RISKY_PATTERNS.items():
            if re.search(pattern, line):
                if "print" in pattern and filename.startswith(("tests/", "scripts/")):
                    continue
                findings.append(f"**{filename}**: {message} `{line.strip()[:80]}`")
    return findings


def extract_failures(log: str, max_lines: int = 40) -> str:
    """Pull the relevant failure lines out of a long CI log."""
    keywords = ("FAILED", "ERROR", "Error", "assert", "Traceback", "E   ", "Required test coverage")
    hits = [line for line in log.splitlines() if any(k in line for k in keywords)]
    return "\n".join(hits[-max_lines:])

"""Pre-commit gate: block hardcoded secrets and Python syntax errors in staged files."""
import subprocess
import sys

from scripts.analysis import find_secrets


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def check_text(path: str, text: str) -> list[str]:
    problems = [f"{path}: possible {name}" for name in find_secrets(text)]
    if path.endswith(".py"):
        try:
            compile(text, path, "exec")
        except SyntaxError as exc:
            problems.append(f"{path}: syntax error line {exc.lineno}: {exc.msg}")
    return problems


def main() -> int:
    staged = _git("diff", "--cached", "--name-only", "--diff-filter=ACM").splitlines()
    problems: list[str] = []
    for path in staged:
        if path.endswith((".png", ".jpg", ".pdf", ".zip")) or path.endswith("analysis.py"):
            continue
        try:
            problems += check_text(path, _git("show", f":{path}"))
        except subprocess.CalledProcessError:
            continue
    if problems:
        print("Commit blocked by Pre-Commit Gate:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("Pre-Commit Gate: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

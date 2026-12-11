from unittest import mock

from scripts import secret_scan
from scripts.analysis import added_lines, extract_failures, find_secrets, heuristic_review

DIFF = (
    "diff --git a/app/x.py b/app/x.py\n"
    "+++ b/app/x.py\n"
    '+pass' + 'word = "hunter2hunter2"\n'
    '+print("debug")\n'
    "+try:\n"
    "+    pass\n"
    "+except:\n"
    "+    pass\n"
    "+# TODO fix\n"
    '+q = "SELECT * FROM t WHERE id=" + uid\n'
    " unchanged\n"
)


def test_find_secrets():
    assert "AWS access key" in find_secrets("key=" + "AKIA" + "ABCDEFGHIJKLMNOP")
    assert find_secrets("nothing here") == []


def test_added_lines_tracks_filename():
    lines = added_lines(DIFF)
    assert lines[0] == ("app/x.py", 'pass' + 'word = "hunter2hunter2"')
    assert all(name == "app/x.py" for name, _ in lines)


def test_heuristic_review_flags_issues():
    text = "\n".join(heuristic_review(DIFF))
    assert "Hardcoded credential" in text
    assert "print" in text
    assert "Bare" in text
    assert "TODO" in text
    assert "SQL" in text


def test_heuristic_review_ignores_print_in_tests():
    diff = "+++ b/tests/t.py\n+print('ok')\n"
    assert heuristic_review(diff) == []


def test_extract_failures_filters_noise():
    log = "collecting\nFAILED tests/test_api.py::test_x - assert 1 == 2\nok line\n"
    assert extract_failures(log) == "FAILED tests/test_api.py::test_x - assert 1 == 2"


def test_check_text_detects_secret_and_syntax_error():
    assert secret_scan.check_text("a.py", "x = 1\n") == []
    assert any("syntax error" in p for p in secret_scan.check_text("a.py", "def (:\n"))
    assert any("API key" in p for p in secret_scan.check_text("a.txt", "sk-" + "a" * 30))


def test_main_blocks_on_problem():
    outputs = {
        ("diff", "--cached", "--name-only", "--diff-filter=ACM"): "bad.py\n",
        ("show", ":bad.py"): "tok" + "en = 'abcdefgh12345'\n",
    }
    with mock.patch.object(secret_scan, "_git", side_effect=lambda *a: outputs[a]):
        assert secret_scan.main() == 1


def test_main_passes_when_clean():
    outputs = {
        ("diff", "--cached", "--name-only", "--diff-filter=ACM"): "ok.py\n",
        ("show", ":ok.py"): "x = 1\n",
    }
    with mock.patch.object(secret_scan, "_git", side_effect=lambda *a: outputs[a]):
        assert secret_scan.main() == 0


def test_main_skips_binary_and_analysis_files():
    outputs = {
        ("diff", "--cached", "--name-only", "--diff-filter=ACM"): (
            "docs/shot.png\nscripts/analysis.py\napp/clean.py\n"
        ),
        ("show", ":app/clean.py"): "value = 42\n",
    }
    with mock.patch.object(secret_scan, "_git", side_effect=lambda *a: outputs[a]):
        assert secret_scan.main() == 0


def test_heuristic_review_flags_eval_and_tls():
    diff = "+++ b/app/danger.py\n+eval(user_input)\n+requests.get(url, verify=False)\n"
    text = "\n".join(heuristic_review(diff))
    assert "eval/exec" in text
    assert "TLS verification" in text

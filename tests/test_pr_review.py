import json
import re

from pr_review.diff import added_lines
from pr_review.swarm import load_board, review, save_board, to_markdown
from src.swarm.models import ModelResult

DIFF = """diff --git a/app.py b/app.py
--- a/app.py
+++ b/app.py
@@ -1,2 +1,3 @@
 import db
-old = 1
+query = "SELECT * FROM users WHERE id=" + user_id
+db.run(query)
"""
QUOTE = 'query = "SELECT * FROM users WHERE id=" + user_id'


class FakeCaller:
    def __init__(self, findings=(), fail=False, verdict=("unsure", "")):
        self.findings, self.fail, self.verdict = list(findings), fail, verdict

    def complete(self, prompt, **kwargs):
        if self.fail:
            raise RuntimeError("quota")
        if "no longer in the diff" in prompt:
            answer = {"verdict": self.verdict[0], "quote": self.verdict[1]}
            return ModelResult(json.dumps(answer), 1, 1, 2, "fake", 0)
        if "teammates put these findings" in prompt:
            ids = re.findall(r"^\[(\w+)\]", prompt, re.M)
            questions = re.findall(r"open question \[(\w+)\]", prompt)
            answer = {"reviews": [{"id": i, "verdict": "challenge", "reason": "check caller"} for i in ids],
                      "answers": [{"question_id": q, "answer": "No."} for q in questions]}
            return ModelResult(json.dumps(answer), 1, 1, 2, "fake", 0)
        mine = self.findings if "the security reviewer" in prompt else []
        return ModelResult(json.dumps({"findings": mine}), 1, 1, 2, "fake", 0)


def finding(quote=QUOTE):
    return {"file": "app.py", "quote": quote, "severity": "high", "problem": "SQL injection."}


def test_parses_new_line_numbers():
    assert added_lines(DIFF)["app.py"] == [(2, QUOTE), (3, "db.run(query)")]


def test_drops_findings_without_evidence():
    report = review(added_lines(DIFF), load_board_empty(), FakeCaller([finding("made up")]))
    assert report.new == [] and report.rejected == 1


def test_remembers_findings_between_runs(tmp_path):
    path = tmp_path / "board.json"
    board = load_board(path)
    assert len(review(added_lines(DIFF), board, FakeCaller([finding()])).new) == 1
    save_board(board, path)

    board = load_board(path)
    second = review(added_lines(DIFF), board, FakeCaller([finding()]))
    assert (len(second.new), len(second.still_open), second.run) == (0, 1, 2)

    fixed = added_lines(DIFF.replace(QUOTE, "query = safe_query(user_id)"))
    third = review(fixed, board, FakeCaller())
    assert (len(third.recheck), third.resolved) == (1, [])

    checked = FakeCaller(verdict=("fixed", "query = safe_query(user_id)"))
    assert len(review(fixed, board, checked).resolved) == 1

    fourth = review(added_lines(DIFF), board, FakeCaller([finding()]))
    assert len(fourth.new) == 1 and len(board.entries) == 1


def test_teammates_challenge_and_answer(tmp_path):
    board = load_board(tmp_path / "board.json")
    asked = dict(finding(), question="Is user_id validated earlier?")
    report = review(added_lines(DIFF), board, FakeCaller([asked]))
    text = to_markdown(report)
    assert "challenged by bugs: check caller" in text and "answered: No." in text
    assert [s.status for s in board.signals] == ["addressed"]

    save_board(board, tmp_path / "board.json")
    again = load_board(tmp_path / "board.json")
    assert [s.status for s in again.signals] == ["addressed"]
    assert again.entries[0].tags == board.entries[0].tags


def test_failed_agents_are_reported():
    report = review(added_lines(DIFF), load_board_empty(), FakeCaller(fail=True))
    assert len(report.errors) == 3
    assert "Incomplete review" in to_markdown(report)


def load_board_empty():
    from src.swarm.blackboard import Blackboard
    return Blackboard()

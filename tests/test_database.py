from pathlib import Path

from interview_mcp.database import InterviewRepository


def test_question_attempt_and_summary(tmp_path: Path):
    repo = InterviewRepository(tmp_path / "test.sqlite3")
    question = repo.add_question(
        "Python", "What is a list?", "An ordered mutable collection.",
        "beginner", "collections,basics"
    )
    assert question["id"] == 1

    found = repo.search_questions("py", "beginner", 10)
    assert len(found) == 1
    assert found[0]["question"] == "What is a list?"

    attempt = repo.record_attempt(question["id"], "A mutable sequence.", 4, "")
    assert attempt is not None
    assert attempt["self_rating"] == 4

    summary = repo.preparation_summary()
    assert summary["totals"]["total_questions"] == 1
    assert summary["totals"]["total_attempts"] == 1
    assert summary["totals"]["questions_practised"] == 1
    assert summary["topic_breakdown"][0]["topic"] == "Python"


def test_unknown_question_attempt_returns_none(tmp_path: Path):
    repo = InterviewRepository(tmp_path / "test.sqlite3")
    assert repo.record_attempt(999, "answer", 3, "") is None

"""MCP server exposing interview-preparation tools."""
from __future__ import annotations

import logging
import sqlite3

from mcp.server.fastmcp import FastMCP

from .config import get_database_path
from .database import InterviewRepository

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP(
    "Interview Preparation Assistant",
    instructions=(
        "Help users maintain a technical interview question bank and track "
        "their practice. Add questions before searching or recording attempts. "
        "Use the returned question ID when recording a practice attempt."
    ),
)
repository = InterviewRepository(get_database_path())

VALID_DIFFICULTIES = {"beginner", "intermediate", "advanced"}


@mcp.tool()
def add_interview_question(
    topic: str,
    question: str,
    expected_answer: str,
    difficulty: str,
    tags: str = "",
) -> dict:
    """Add a question to the interview question bank.

    Args:
        topic: Subject area, such as Java, Python, SQL, or DBMS.
        question: The interview question text.
        expected_answer: Reference points or an answer explanation.
        difficulty: One of beginner, intermediate, or advanced.
        tags: Optional comma-separated keywords.
    """
    values = {
        "topic": topic.strip(),
        "question": question.strip(),
        "expected_answer": expected_answer.strip(),
        "difficulty": difficulty.strip().lower(),
        "tags": tags.strip(),
    }
    if not all(values[key] for key in ("topic", "question", "expected_answer", "difficulty")):
        return {"success": False, "error": "Topic, question, expected_answer and difficulty are required."}
    if values["difficulty"] not in VALID_DIFFICULTIES:
        return {"success": False, "error": "Difficulty must be beginner, intermediate, or advanced."}
    try:
        record = repository.add_question(**values)
        return {"success": True, "message": "Question added.", "question": record}
    except sqlite3.IntegrityError:
        return {"success": False, "error": "This question already exists in the question bank."}
    except sqlite3.Error:
        logger.exception("Could not add interview question")
        return {"success": False, "error": "A database error occurred while adding the question."}


@mcp.tool()
def search_interview_questions(
    topic: str = "",
    difficulty: str = "",
    limit: int = 10,
) -> dict:
    """Search saved interview questions by topic and/or difficulty.

    Args:
        topic: Optional partial topic name. Leave empty to search all topics.
        difficulty: Optional beginner, intermediate, or advanced filter.
        limit: Maximum number of results, from 1 through 50.
    """
    normalized_difficulty = difficulty.strip().lower()
    if normalized_difficulty and normalized_difficulty not in VALID_DIFFICULTIES:
        return {"success": False, "error": "Difficulty must be beginner, intermediate, or advanced."}
    if not isinstance(limit, int) or not 1 <= limit <= 50:
        return {"success": False, "error": "Limit must be an integer between 1 and 50."}
    try:
        records = repository.search_questions(
            topic.strip() or None, normalized_difficulty or None, limit
        )
        return {"success": True, "count": len(records), "questions": records}
    except sqlite3.Error:
        logger.exception("Could not search interview questions")
        return {"success": False, "error": "A database error occurred while searching."}


@mcp.tool()
def record_practice_attempt(
    question_id: int,
    answer: str,
    self_rating: int,
    notes: str = "",
) -> dict:
    """Save a practice attempt for a question.

    Args:
        question_id: ID returned by add_interview_question or search_interview_questions.
        answer: The answer the student gave during practice.
        self_rating: Self-assessment from 1 (needs work) to 5 (confident).
        notes: Optional areas to improve.
    """
    if not isinstance(question_id, int) or question_id < 1:
        return {"success": False, "error": "Question ID must be a positive integer."}
    if not answer.strip():
        return {"success": False, "error": "Answer cannot be empty."}
    if not isinstance(self_rating, int) or not 1 <= self_rating <= 5:
        return {"success": False, "error": "Self-rating must be an integer from 1 to 5."}
    try:
        record = repository.record_attempt(question_id, answer.strip(), self_rating, notes.strip())
        if record is None:
            return {"success": False, "error": f"No question exists with ID {question_id}."}
        return {"success": True, "message": "Practice attempt saved.", "attempt": record}
    except sqlite3.Error:
        logger.exception("Could not save practice attempt")
        return {"success": False, "error": "A database error occurred while saving the attempt."}


@mcp.tool()
def get_preparation_summary() -> dict:
    """Return overall practice statistics and a topic-wise breakdown."""
    try:
        return {"success": True, **repository.preparation_summary()}
    except sqlite3.Error:
        logger.exception("Could not build preparation summary")
        return {"success": False, "error": "A database error occurred while creating the summary."}


def main() -> None:
    """Run the MCP server over stdio for MCP-compatible clients."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

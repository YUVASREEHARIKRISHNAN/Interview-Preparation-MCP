"""SQLite persistence and data access for interview preparation."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


SCHEMA = """
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    question TEXT NOT NULL UNIQUE,
    expected_answer TEXT NOT NULL,
    difficulty TEXT NOT NULL CHECK (difficulty IN ('beginner', 'intermediate', 'advanced')),
    tags TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    answer TEXT NOT NULL,
    self_rating INTEGER NOT NULL CHECK (self_rating BETWEEN 1 AND 5),
    notes TEXT NOT NULL DEFAULT '',
    attempted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_questions_topic ON questions(topic);
CREATE INDEX IF NOT EXISTS idx_attempts_question ON attempts(question_id);
"""


class InterviewRepository:
    """Small repository wrapping all database operations."""

    def __init__(self, database_path: Path):
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(SCHEMA)

    def add_question(
        self, topic: str, question: str, expected_answer: str,
        difficulty: str, tags: str
    ) -> dict[str, Any]:
        with self.connect() as connection:
            cursor = connection.execute(
                """INSERT INTO questions
                   (topic, question, expected_answer, difficulty, tags)
                   VALUES (?, ?, ?, ?, ?)""",
                (topic, question, expected_answer, difficulty, tags),
            )
            row = connection.execute(
                "SELECT * FROM questions WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
            return dict(row)

    def search_questions(
        self, topic: str | None, difficulty: str | None, limit: int
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        parameters: list[Any] = []
        if topic:
            clauses.append("LOWER(topic) LIKE LOWER(?)")
            parameters.append(f"%{topic}%")
        if difficulty:
            clauses.append("difficulty = ?")
            parameters.append(difficulty)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        parameters.append(limit)
        with self.connect() as connection:
            rows = connection.execute(
                f"""SELECT id, topic, question, expected_answer, difficulty,
                           tags, created_at
                    FROM questions {where}
                    ORDER BY topic COLLATE NOCASE, id
                    LIMIT ?""",
                parameters,
            ).fetchall()
            return [dict(row) for row in rows]

    def record_attempt(
        self, question_id: int, answer: str, self_rating: int, notes: str
    ) -> dict[str, Any] | None:
        with self.connect() as connection:
            exists = connection.execute(
                "SELECT id FROM questions WHERE id = ?", (question_id,)
            ).fetchone()
            if exists is None:
                return None
            cursor = connection.execute(
                """INSERT INTO attempts
                   (question_id, answer, self_rating, notes)
                   VALUES (?, ?, ?, ?)""",
                (question_id, answer, self_rating, notes),
            )
            row = connection.execute(
                """SELECT a.id, a.question_id, q.topic, q.question,
                          a.answer, a.self_rating, a.notes, a.attempted_at
                   FROM attempts a JOIN questions q ON q.id = a.question_id
                   WHERE a.id = ?""",
                (cursor.lastrowid,),
            ).fetchone()
            return dict(row)

    def preparation_summary(self) -> dict[str, Any]:
        with self.connect() as connection:
            totals = connection.execute(
                """SELECT
                     (SELECT COUNT(*) FROM questions) AS total_questions,
                     (SELECT COUNT(*) FROM attempts) AS total_attempts,
                     (SELECT COUNT(DISTINCT question_id) FROM attempts) AS questions_practised,
                     (SELECT ROUND(AVG(self_rating), 2) FROM attempts) AS average_self_rating"""
            ).fetchone()
            by_topic = connection.execute(
                """SELECT q.topic, COUNT(a.id) AS attempts,
                          ROUND(AVG(a.self_rating), 2) AS average_rating
                   FROM questions q
                   LEFT JOIN attempts a ON a.question_id = q.id
                   GROUP BY q.topic
                   ORDER BY q.topic COLLATE NOCASE"""
            ).fetchall()
            return {
                "totals": dict(totals),
                "topic_breakdown": [dict(row) for row in by_topic],
            }

"""
SQLite database manager for the AI Support Email Analysis System (MVP).

Stores full pipeline results per email for audit and debugging purposes.
"""

import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from src.utils.logger import get_logger

logger = get_logger(__name__)


class DatabaseManager:
    """Lightweight SQLite manager for storing pipeline results.

    Args:
        db_path: Path to the SQLite database file.
    """

    def __init__(self, db_path: str = "data/emails.db") -> None:
        self._path = Path(db_path)
        os.makedirs(self._path.parent, exist_ok=True)

    def init(self) -> None:
        """Create the database schema if it does not already exist."""
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS processed_emails (
                    id              INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_id        TEXT UNIQUE NOT NULL,
                    sender          TEXT,
                    subject         TEXT,
                    company_name    TEXT,
                    contact         TEXT,
                    requirement     TEXT,
                    product         TEXT,
                    priority        TEXT,
                    solution        TEXT,
                    response_draft  TEXT,
                    processed_at    TEXT NOT NULL
                )
            """)
        logger.info("Database initialised at %s", self._path)

    def save(
        self,
        email_id: str,
        email: Any,
        extracted: Dict[str, Any],
        solution: str,
        response_draft: str,
    ) -> None:
        """Persist a pipeline result row.

        Args:
            email_id: Unique identifier for the email.
            email: Processed email object (must have sender, subject attrs).
            extracted: Dict with company_name, contact, requirement, product, priority.
            solution: Generated solution text.
            response_draft: Generated response email draft.
        """
        row = {
            "email_id": email_id,
            "sender": getattr(email, "sender", ""),
            "subject": getattr(email, "subject", ""),
            "company_name": extracted.get("company_name", ""),
            "contact": extracted.get("contact", ""),
            "requirement": extracted.get("requirement", ""),
            "product": extracted.get("product", ""),
            "priority": extracted.get("priority", ""),
            "solution": solution,
            "response_draft": response_draft,
            "processed_at": datetime.now().isoformat(),
        }

        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO processed_emails
                    (email_id, sender, subject, company_name, contact,
                     requirement, product, priority, solution, response_draft, processed_at)
                VALUES
                    (:email_id, :sender, :subject, :company_name, :contact,
                     :requirement, :product, :priority, :solution, :response_draft, :processed_at)
                """,
                row,
            )
        logger.debug("Saved result for email_id=%s", email_id)

    def get(self, email_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a stored result by email ID."""
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT * FROM processed_emails WHERE email_id = ?", (email_id,)
            )
            row = cursor.fetchone()
            if row:
                cols = [d[0] for d in cursor.description]
                return dict(zip(cols, row))
        return None

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self._path))
        conn.row_factory = sqlite3.Row
        return conn

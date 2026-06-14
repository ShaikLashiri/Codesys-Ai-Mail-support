"""
Email reader for the AI Support Email Analysis System (MVP).

Reads emails from a local JSON file (data/sample_emails.json).
Outlook / IMAP support will be added in a future phase via email_reader_outlook.py.

Expected JSON format:
[
  {
    "id": "email-001",
    "sender": "John Doe <john@acme.com>",
    "subject": "Inquiry about CODESYS HMI",
    "body": "Hi, we are looking for a solution..."
  },
  ...
]
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List

from src.utils.logger import get_logger

logger = get_logger(__name__)


class EmailReader:
    """Reads emails from a local JSON file.

    Args:
        source_path: Path to the sample_emails.json file.
    """

    def __init__(self, source_path: str = "data/sample_emails.json") -> None:
        self._source_path = Path(source_path)

    def read_emails(self) -> List[Dict[str, Any]]:
        """Read all emails from the configured JSON source file.

        Returns:
            List of raw email dicts, each containing at minimum:
            ``id``, ``sender``, ``subject``, ``body``.

        Raises:
            FileNotFoundError: If the source file does not exist.
            ValueError: If the file is not valid JSON or not a list.
        """
        if not self._source_path.exists():
            logger.error("Email source file not found: %s", self._source_path)
            raise FileNotFoundError(
                f"Email source file not found: {self._source_path}\n"
                f"Please create it with sample email data."
            )

        with open(self._source_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)

        if not isinstance(data, list):
            raise ValueError(
                f"Expected a JSON array in {self._source_path}, got {type(data).__name__}"
            )

        logger.info("Read %d email(s) from %s", len(data), self._source_path)
        return data

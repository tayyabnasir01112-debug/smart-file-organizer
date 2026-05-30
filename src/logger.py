"""
Audit Logger - Structured logging for all file operations.
"""

import json
import logging
from datetime import datetime
from pathlib import Path


class AuditLogger:
    def __init__(self, log_path: str = "logs/organizer.log"):
        Path(log_path).parent.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(
            filename=log_path,
            level=logging.INFO,
            format="%(message)s",
        )
        self._logger = logging.getLogger("audit")

    def log(self, result: dict):
        entry = {**result, "logged_at": datetime.now().isoformat()}
        self._logger.info(json.dumps(entry))

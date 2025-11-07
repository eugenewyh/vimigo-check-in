"""Simple JSONL-based history logger for check-in events."""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from threading import Lock
from typing import Any, Dict, List


@dataclass
class HistoryEntry:
    action: str
    success: bool
    message: str
    timestamp: str
    details: Dict[str, Any]


class HistoryLogger:
    """Append-only JSONL logger with in-memory locking for concurrency safety."""

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()

    def append(self, entry: HistoryEntry) -> None:
        """Append a history entry to disk."""
        serialized = json.dumps(asdict(entry), ensure_ascii=False)
        with self._lock:
            with self.file_path.open("a", encoding="utf-8") as f:
                f.write(serialized + "\n")

    def read_last(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Return the most recent entries, newest first."""
        if not self.file_path.exists():
            return []

        with self._lock:
            lines = self.file_path.read_text(encoding="utf-8").splitlines()

        recent = lines[-limit:]
        return [json.loads(line) for line in reversed(recent)]

    def clear(self) -> None:
        """Remove all history entries."""
        with self._lock:
            if self.file_path.exists():
                self.file_path.unlink()
            # Recreate empty file to keep folder permissions consistent
            self.file_path.touch()


def create_history_entry(action: str, success: bool, message: str, details: Dict[str, Any]) -> HistoryEntry:
    """Helper to construct timestamped entries consistently."""
    return HistoryEntry(
        action=action,
        success=success,
        message=message,
        timestamp=datetime.utcnow().isoformat() + "Z",
        details=details,
    )

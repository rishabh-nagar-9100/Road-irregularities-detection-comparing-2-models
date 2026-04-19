"""
JSON-file-based persistent storage for detection results.

Stores results in a single JSON file, one entry per detection session.
Thread-safe via file locking (fcntl advisory lock).
"""
import json
import logging
import fcntl
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import sys

# Fix import path
_src_dir = Path(__file__).parent.parent
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

from src.config import STORAGE_FILE

log = logging.getLogger(__name__)


class ResultStore:
    """Persistent JSON-file storage for detection results."""

    def __init__(self, path: Optional[Path] = None):
        self.path = Path(path) if path else STORAGE_FILE
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write([])
            log.info("Created storage file: %s", self.path)

    # ── low-level I/O ─────────────────────────────────────
    def _read(self) -> List[Dict[str, Any]]:
        try:
            with open(self.path, "r") as f:
                fcntl.flock(f, fcntl.LOCK_SH)
                data = json.load(f)
                fcntl.flock(f, fcntl.LOCK_UN)
                return data
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _write(self, data: List[Dict[str, Any]]):
        with open(self.path, "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            json.dump(data, f, indent=2, default=str)
            fcntl.flock(f, fcntl.LOCK_UN)

    # ── CRUD ──────────────────────────────────────────────
    def save(self, entry: Dict[str, Any]) -> str:
        """Save a detection result entry. Returns the generated ID."""
        rid = str(uuid.uuid4())[:8]
        entry["id"] = rid
        entry["created_at"] = datetime.now().isoformat()
        data = self._read()
        data.append(entry)
        self._write(data)
        log.info("Saved result %s (%d detections)", rid, len(entry.get("detections", [])))
        return rid

    def get_all(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        data = self._read()
        return data[offset: offset + limit]

    def get_by_id(self, result_id: str) -> Optional[Dict[str, Any]]:
        for entry in self._read():
            if entry.get("id") == result_id:
                return entry
        return None

    def get_all_detections(self) -> List[Dict[str, Any]]:
        """Flatten all detections from every entry."""
        out = []
        for entry in self._read():
            out.extend(entry.get("detections", []))
        return out

    def count(self) -> int:
        return len(self._read())

    def clear(self) -> int:
        n = self.count()
        self._write([])
        log.info("Cleared %d stored results", n)
        return n

    def query(self, severity: Optional[str] = None,
              class_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """Query detections with optional filters."""
        dets = self.get_all_detections()
        if severity:
            dets = [d for d in dets if d.get("severity") == severity]
        if class_name:
            dets = [d for d in dets if d.get("class") == class_name]
        return dets

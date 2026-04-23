from __future__ import annotations

import json
import re
from pathlib import Path

from app.models.session_record import SessionRecord


_FILENAME_SAFE_RE = re.compile(r"[^A-Za-z0-9._-]+")


def build_session_filename(index_name: str, explored_at: str) -> str:
	"""Build a deterministic, filesystem-safe session filename."""
	safe_index = _FILENAME_SAFE_RE.sub("_", index_name).strip("._") or "index"
	safe_timestamp = explored_at.replace(":", "-")
	return f"{safe_index}__{safe_timestamp}.json"


def save_session_record(record: SessionRecord, session_dir: str | Path) -> Path:
	"""Persist one reconnaissance session to JSON."""
	output_dir = Path(session_dir)
	output_dir.mkdir(parents=True, exist_ok=True)
	output_path = output_dir / build_session_filename(record.index, record.explored_at)
	output_path.write_text(json.dumps(record.to_dict(), indent=2, sort_keys=True), encoding="utf-8")
	return output_path


def load_session_record(session_path: str | Path) -> dict:
	"""Load a previously persisted reconnaissance session."""
	return json.loads(Path(session_path).read_text(encoding="utf-8"))

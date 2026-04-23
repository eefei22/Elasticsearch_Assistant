from __future__ import annotations

from pathlib import Path

from app.models.session_record import SessionRecord
from app.models.step_result import StepResult
from app.session_store.json_store import build_session_filename, load_session_record, save_session_record


def test_build_session_filename_is_filesystem_safe() -> None:
	filename = build_session_filename("penril/httpd:logs", "2026-04-23T10:15:00+00:00")
	assert filename.endswith(".json")
	assert "/" not in filename
	assert ":" not in filename


def test_save_and_load_session_record(tmp_path: Path) -> None:
	record = SessionRecord.new(index="sample-index", explored_at="2026-04-23T10:15:00+00:00")
	record.add_step("count", StepResult.success(raw={"count": 7}, summary={"doc_count": 7}))

	path = save_session_record(record, tmp_path)
	loaded = load_session_record(path)

	assert loaded["index"] == "sample-index"
	assert loaded["steps"]["count"]["summary"]["doc_count"] == 7

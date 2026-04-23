from __future__ import annotations

from pathlib import Path

from app.controller.reconnaissance import run_initial_overview


class _FakeIndices:
	def get_alias(self, index="*"):
		return {"sample-index": {"aliases": {}}}

	def get(self, index):
		return {index: {"mappings": {"properties": {"@timestamp": {"type": "date"}, "message": {"type": "text"}}}}}

	def get_mapping(self, index):
		return {index: {"mappings": {"properties": {"@timestamp": {"type": "date"}, "message": {"type": "text"}}}}}


class _FakeClient:
	def __init__(self):
		self.indices = _FakeIndices()

	def info(self):
		return {"version": {"number": "8.0.0"}}

	def field_caps(self, index, fields="*"):
		return {
			"fields": {
				"@timestamp": {"date": {"searchable": True, "aggregatable": True}},
				"message": {"text": {"searchable": True, "aggregatable": False}},
			}
		}

	def count(self, index):
		return {"count": 12}

	class esql:
		@staticmethod
		def query(query):
			if "STATS" in query:
				return {"values": [["2026-04-01T00:00:00Z", "2026-04-02T00:00:00Z"]]}
			return {"values": [[1], [2]]}


def test_run_initial_overview_builds_session_and_persists(tmp_path: Path) -> None:
	record = run_initial_overview(
		"sample-index",
		client=_FakeClient(),
		session_dir=tmp_path,
	)

	assert record.index == "sample-index"
	assert record.steps["count"].summary["doc_count"] == 12
	assert record.steps["sample_docs"].summary["rows_returned"] == 2
	assert record.steps["time_coverage"].summary["min_ts"] == "2026-04-01T00:00:00Z"
	assert any(path.suffix == ".json" for path in tmp_path.iterdir())

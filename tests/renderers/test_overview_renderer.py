from __future__ import annotations

from app.models.session_record import SessionRecord
from app.models.step_result import StepResult
from app.renderers.overview_renderer import render_overview


def test_render_overview_includes_key_sections() -> None:
	record = SessionRecord.new(index="sample-index", explored_at="2026-04-23T10:15:00+00:00")
	record.add_step("count", StepResult.success(raw={"count": 5}, summary={"doc_count": 5}))
	record.add_step("mapping", StepResult.success(raw={}, summary={"field_count": 2, "type_counts": {"text": 1, "keyword": 1}}))
	record.add_step("field_caps", StepResult.success(raw={}, summary={"searchable_fields": ["message"], "aggregatable_fields": ["module"], "date_like_fields": ["@timestamp"], "text_fields": ["message"], "numeric_fields": []}))
	record.add_step("sample_docs", StepResult.success(raw={}, summary={"rows_returned": 1}))
	record.add_step("time_coverage", StepResult.skipped_step("No timestamp field found"))

	output = render_overview(record)

	assert "Index: sample-index" in output
	assert "Document Count" in output
	assert "Mapping Summary" in output
	assert "Field Capabilities" in output
	assert "Sample Documents" in output

from app.models.session_record import SessionRecord
from app.models.step_result import StepResult


def test_session_record_add_step_and_serialize() -> None:
	record = SessionRecord.new(index="penril-httpd-logs", explored_at="2026-04-23T10:15:00+00:00")
	record.add_step("count", StepResult.success(raw={"count": 123}, summary={"doc_count": 123}))

	payload = record.to_dict()

	assert payload["index"] == "penril-httpd-logs"
	assert payload["explored_at"] == "2026-04-23T10:15:00+00:00"
	assert payload["steps"]["count"]["ok"] is True
	assert payload["steps"]["count"]["summary"]["doc_count"] == 123


def test_session_record_new_sets_timestamp() -> None:
	record = SessionRecord.new(index="sample-index")
	assert record.explored_at
	assert "T" in record.explored_at

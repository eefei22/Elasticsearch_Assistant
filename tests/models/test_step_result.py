from app.models.step_result import StepResult


def test_step_result_success_serialization() -> None:
	result = StepResult.success(raw={"a": 1}, summary={"doc_count": 10})

	assert result.ok is True
	assert result.error_message is None
	assert result.skipped is False
	assert result.to_dict() == {
		"ok": True,
		"error_message": None,
		"raw": {"a": 1},
		"summary": {"doc_count": 10},
		"skipped": False,
	}


def test_step_result_failure_serialization() -> None:
	result = StepResult.failure("failed to query count", raw={"status": 500})

	assert result.ok is False
	assert result.error_message == "failed to query count"
	assert result.skipped is False
	assert result.summary == {}


def test_step_result_skipped_state() -> None:
	result = StepResult.skipped_step("No timestamp field found")

	assert result.ok is False
	assert result.skipped is True
	assert result.error_message == "No timestamp field found"

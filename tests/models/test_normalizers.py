from app.models.normalizers import infer_timestamp_field
from app.models.normalizers import summarize_field_caps
from app.models.normalizers import summarize_mapping


def test_summarize_mapping_flattens_fields_and_counts_types() -> None:
	mapping_raw = {
		"penril-httpd-logs": {
			"mappings": {
				"properties": {
					"@timestamp": {"type": "date_nanos"},
					"message": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
					"pid": {"type": "long"},
					"http": {
						"properties": {
							"status": {"type": "integer"},
						}
					},
				}
			}
		}
	}

	summary = summarize_mapping(mapping_raw)

	assert summary["field_count"] == 6
	assert summary["fields"]["@timestamp"] == "date_nanos"
	assert summary["fields"]["message.keyword"] == "keyword"
	assert summary["fields"]["http"] == "object"
	assert summary["fields"]["http.status"] == "integer"
	assert summary["type_counts"]["date_nanos"] == 1
	assert summary["type_counts"]["object"] == 1


def test_summarize_field_caps_groups_fields_by_capability() -> None:
	field_caps_raw = {
		"fields": {
			"@timestamp": {"date": {"searchable": True, "aggregatable": True}},
			"message": {"text": {"searchable": True, "aggregatable": False}},
			"pid": {"long": {"searchable": True, "aggregatable": True}},
			"module": {"keyword": {"searchable": True, "aggregatable": True}},
		}
	}

	summary = summarize_field_caps(field_caps_raw)

	assert summary["date_like_fields"] == ["@timestamp"]
	assert "message" in summary["searchable_fields"]
	assert "message" not in summary["aggregatable_fields"]
	assert summary["text_fields"] == ["message"]
	assert summary["numeric_fields"] == ["pid"]


def test_infer_timestamp_field_prefers_candidate_order() -> None:
	mapping_summary = {
		"fields": {
			"event_time": "date",
			"ts": "date_nanos",
		}
	}
	field_caps_summary = {
		"date_like_fields": ["event_time", "ts"],
	}

	selected = infer_timestamp_field(mapping_summary=mapping_summary, field_caps_summary=field_caps_summary)
	assert selected == "event_time"


def test_infer_timestamp_field_returns_none_if_no_date_field() -> None:
	mapping_summary = {"fields": {"message": "text", "module": "keyword"}}
	field_caps_summary = {"date_like_fields": []}

	selected = infer_timestamp_field(mapping_summary=mapping_summary, field_caps_summary=field_caps_summary)
	assert selected is None

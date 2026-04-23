from __future__ import annotations

from collections import Counter
from typing import Any

DATE_TYPES = {"date", "date_nanos"}
TEXT_TYPES = {"text", "match_only_text"}
NUMERIC_TYPES = {
	"byte",
	"short",
	"integer",
	"long",
	"float",
	"double",
	"half_float",
	"scaled_float",
	"unsigned_long",
}

DEFAULT_TIMESTAMP_CANDIDATES = [
	"@timestamp",
	"timestamp",
	"event_time",
	"time",
	"ts",
]


def _collect_mapping_fields(properties: dict[str, Any], out: dict[str, str], prefix: str = "") -> None:
	for field_name, field_def in properties.items():
		full_name = f"{prefix}.{field_name}" if prefix else field_name

		field_type = field_def.get("type")
		if field_type:
			out[full_name] = field_type
		elif "properties" in field_def:
			out[full_name] = "object"
		else:
			out[full_name] = "unknown"

		sub_fields = field_def.get("fields", {})
		for sub_field_name, sub_field_def in sub_fields.items():
			sub_full_name = f"{full_name}.{sub_field_name}"
			out[sub_full_name] = sub_field_def.get("type", "unknown")

		nested_properties = field_def.get("properties", {})
		if nested_properties:
			_collect_mapping_fields(nested_properties, out, prefix=full_name)


def flatten_mapping_fields(mapping_raw: dict[str, Any]) -> dict[str, str]:
	"""Flatten ES mapping response into {field_name: field_type}."""
	flattened: dict[str, str] = {}

	for index_value in mapping_raw.values():
		properties = index_value.get("mappings", {}).get("properties", {})
		_collect_mapping_fields(properties, flattened)

	return dict(sorted(flattened.items(), key=lambda item: item[0]))


def summarize_mapping(mapping_raw: dict[str, Any]) -> dict[str, Any]:
	fields = flatten_mapping_fields(mapping_raw)
	type_counts = dict(sorted(Counter(fields.values()).items(), key=lambda item: item[0]))

	return {
		"field_count": len(fields),
		"fields": fields,
		"type_counts": type_counts,
	}


def summarize_field_caps(field_caps_raw: dict[str, Any]) -> dict[str, Any]:
	"""Summarize field capability response into queryable field groups."""
	fields_raw = field_caps_raw.get("fields", {})

	searchable_fields: set[str] = set()
	aggregatable_fields: set[str] = set()
	date_like_fields: set[str] = set()
	text_fields: set[str] = set()
	numeric_fields: set[str] = set()

	for field_name, typed_caps in fields_raw.items():
		for field_type, capability in typed_caps.items():
			if capability.get("searchable"):
				searchable_fields.add(field_name)
			if capability.get("aggregatable"):
				aggregatable_fields.add(field_name)
			if field_type in DATE_TYPES:
				date_like_fields.add(field_name)
			if field_type in TEXT_TYPES:
				text_fields.add(field_name)
			if field_type in NUMERIC_TYPES:
				numeric_fields.add(field_name)

	return {
		"searchable_fields": sorted(searchable_fields),
		"aggregatable_fields": sorted(aggregatable_fields),
		"date_like_fields": sorted(date_like_fields),
		"text_fields": sorted(text_fields),
		"numeric_fields": sorted(numeric_fields),
	}


def infer_timestamp_field(
	mapping_summary: dict[str, Any] | None = None,
	field_caps_summary: dict[str, Any] | None = None,
	preferred_candidates: list[str] | None = None,
) -> str | None:
	"""Pick the best timestamp field candidate for time coverage queries."""
	candidates = preferred_candidates or DEFAULT_TIMESTAMP_CANDIDATES

	mapping_fields = set((mapping_summary or {}).get("fields", {}).keys())
	date_like_fields = set((field_caps_summary or {}).get("date_like_fields", []))

	for candidate in candidates:
		if candidate in mapping_fields or candidate in date_like_fields:
			return candidate

	for field_name in sorted(date_like_fields):
		lowered = field_name.lower()
		if "time" in lowered or "date" in lowered or lowered.endswith("_ts"):
			return field_name

	if date_like_fields:
		return sorted(date_like_fields)[0]

	return None

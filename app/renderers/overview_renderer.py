from __future__ import annotations

from typing import Iterable

from app.models.session_record import SessionRecord


def _format_list(values: Iterable[str]) -> str:
	items = list(values)
	return ", ".join(items) if items else "None"


def render_overview(record: SessionRecord) -> str:
	"""Render a deterministic, human-readable overview."""
	lines: list[str] = []
	lines.append(f"Index: {record.index}")
	lines.append(f"Explored at: {record.explored_at}")
	lines.append("")

	steps = record.steps

	index_info = steps.get("index_info")
	if index_info:
		lines.append("Index Info")
		lines.append(f"- ok: {index_info.ok}")
		if index_info.error_message:
			lines.append(f"- error: {index_info.error_message}")
		lines.append("")

	count = steps.get("count")
	if count:
		lines.append("Document Count")
		lines.append(f"- count: {count.summary.get('doc_count', 'unknown')}")
		lines.append("")

	mapping = steps.get("mapping")
	if mapping:
		lines.append("Mapping Summary")
		lines.append(f"- field count: {mapping.summary.get('field_count', 'unknown')}")
		lines.append(f"- type counts: {mapping.summary.get('type_counts', {})}")
		lines.append("")

	field_caps = steps.get("field_caps")
	if field_caps:
		lines.append("Field Capabilities")
		lines.append(f"- searchable: {_format_list(field_caps.summary.get('searchable_fields', []))}")
		lines.append(f"- aggregatable: {_format_list(field_caps.summary.get('aggregatable_fields', []))}")
		lines.append(f"- date-like: {_format_list(field_caps.summary.get('date_like_fields', []))}")
		lines.append(f"- text: {_format_list(field_caps.summary.get('text_fields', []))}")
		lines.append(f"- numeric: {_format_list(field_caps.summary.get('numeric_fields', []))}")
		lines.append("")

	sample_docs = steps.get("sample_docs")
	if sample_docs:
		lines.append("Sample Documents")
		lines.append(f"- rows returned: {sample_docs.summary.get('rows_returned', 0)}")
		lines.append("")

	time_coverage = steps.get("time_coverage")
	if time_coverage:
		lines.append("Time Coverage")
		if time_coverage.skipped:
			lines.append(f"- skipped: {time_coverage.error_message}")
		else:
			lines.append(f"- min_ts: {time_coverage.summary.get('min_ts', 'unknown')}")
			lines.append(f"- max_ts: {time_coverage.summary.get('max_ts', 'unknown')}")
		lines.append("")

	warnings = [
		f"{name}: {step.error_message}"
		for name, step in steps.items()
		if not step.ok and not step.skipped and step.error_message
	]
	if warnings:
		lines.append("Warnings")
		for warning in warnings:
			lines.append(f"- {warning}")

	return "\n".join(line for line in lines if line is not None).rstrip() + "\n"

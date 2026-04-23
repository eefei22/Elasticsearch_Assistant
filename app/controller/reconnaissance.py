from __future__ import annotations

from pathlib import Path
from typing import Any

from app.client.config import AppConfig, load_config
from app.client.es_client import create_es_client
from app.models.normalizers import (
	infer_timestamp_field,
	summarize_field_caps,
	summarize_mapping,
)
from app.models.session_record import SessionRecord
from app.models.step_result import StepResult
from app.renderers.overview_renderer import render_overview
from app.session_store.json_store import save_session_record
from app.tools.esql import build_sample_docs_query, build_time_coverage_query, run_esql
from app.tools.index_overview import get_count, get_field_caps, get_index_info, get_mapping


def _capture_step(fetcher, summary_builder=None, *, skipped_reason: str | None = None) -> StepResult:
	if skipped_reason:
		return StepResult.skipped_step(skipped_reason)

	try:
		raw = fetcher()
		summary = summary_builder(raw) if summary_builder else {}
		return StepResult.success(raw=raw, summary=summary)
	except Exception as exc:  # pragma: no cover - exercised by live failure paths
		return StepResult.failure(str(exc))


def run_initial_overview(
	index_name: str,
	*,
	config: AppConfig | None = None,
	session_dir: str | Path | None = None,
	client: Any | None = None,
) -> SessionRecord:
	"""Run the fixed Phase 1 reconnaissance pack and persist the session."""
	resolved_config = config or load_config()
	resolved_client = client or create_es_client(resolved_config)
	record = SessionRecord.new(index=index_name)

	index_info_result = _capture_step(lambda: get_index_info(resolved_client, index_name))
	record.add_step("index_info", index_info_result)

	mapping_result = _capture_step(
		lambda: get_mapping(resolved_client, index_name),
		summarize_mapping,
	)
	record.add_step("mapping", mapping_result)

	field_caps_result = _capture_step(
		lambda: get_field_caps(resolved_client, index_name),
		summarize_field_caps,
	)
	record.add_step("field_caps", field_caps_result)

	count_result = _capture_step(
		lambda: get_count(resolved_client, index_name),
		lambda raw: {"doc_count": raw.get("count", 0)},
	)
	record.add_step("count", count_result)

	sample_docs_result = _capture_step(
		lambda: run_esql(
			resolved_client,
			build_sample_docs_query(index_name, limit=resolved_config.recon_sample_doc_limit),
		),
		lambda raw: {"rows_returned": len(raw.get("values", []))},
	)
	record.add_step("sample_docs", sample_docs_result)

	timestamp_field = infer_timestamp_field(
		mapping_summary=mapping_result.summary if mapping_result.ok else None,
		field_caps_summary=field_caps_result.summary if field_caps_result.ok else None,
		preferred_candidates=resolved_config.recon_time_field_candidates,
	)
	if timestamp_field:
		time_coverage_result = _capture_step(
			lambda: run_esql(
				resolved_client,
				build_time_coverage_query(index_name, timestamp_field),
			),
			lambda raw: _summarize_time_coverage(raw),
		)
	else:
		time_coverage_result = StepResult.skipped_step("No timestamp field found")
	record.add_step("time_coverage", time_coverage_result)

	save_session_record(record, session_dir or resolved_config.app_session_dir)
	return record


def _summarize_time_coverage(raw: dict[str, Any]) -> dict[str, Any]:
	rows = raw.get("values", [])
	if not rows:
		return {"min_ts": None, "max_ts": None}

	first_row = rows[0]
	if isinstance(first_row, list) and len(first_row) >= 2:
		return {"min_ts": first_row[0], "max_ts": first_row[1]}
	return {"min_ts": None, "max_ts": None}


def run_and_render(index_name: str, *, config: AppConfig | None = None, session_dir: str | Path | None = None, client: Any | None = None) -> str:
	record = run_initial_overview(index_name, config=config, session_dir=session_dir, client=client)
	return render_overview(record)

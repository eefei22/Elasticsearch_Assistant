from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


@dataclass(frozen=True)
class AppConfig:
	es_host: str
	es_port: int
	es_verify_certs: bool
	es_username: str | None
	es_password: str | None
	es_api_key: str | None
	app_default_index: str | None
	app_session_dir: str
	recon_sample_doc_limit: int
	recon_timeout_seconds: int
	recon_time_field_candidates: list[str]


def _parse_bool(value: str, default: bool = False) -> bool:
	if value is None:
		return default

	normalized = value.strip().lower()
	if normalized in {"1", "true", "yes", "on"}:
		return True
	if normalized in {"0", "false", "no", "off"}:
		return False
	return default


def _load_dotenv(dotenv_path: str = ".env") -> dict[str, str]:
	env_map: dict[str, str] = {}
	path = Path(dotenv_path)
	if not path.exists():
		return env_map

	for line in path.read_text(encoding="utf-8").splitlines():
		stripped = line.strip()
		if not stripped or stripped.startswith("#"):
			continue
		if "=" not in stripped:
			continue
		key, value = stripped.split("=", 1)
		env_map[key.strip()] = value.strip().strip('"').strip("'")
	return env_map


def _merge_env(env_override: Mapping[str, str] | None = None, dotenv_path: str = ".env") -> dict[str, str]:
	# When tests or callers provide an explicit env mapping, use it as-is
	# to avoid surprises from ambient process environment variables.
	if env_override is not None:
		return dict(env_override)

	merged = _load_dotenv(dotenv_path)
	merged.update({k: v for k, v in os.environ.items() if isinstance(v, str)})
	return merged


def load_config(env_override: Mapping[str, str] | None = None, dotenv_path: str = ".env") -> AppConfig:
	env = _merge_env(env_override=env_override, dotenv_path=dotenv_path)

	es_host = env.get("ES_HOST", "").strip()
	if not es_host:
		raise ValueError("ES_HOST is required.")

	es_username = env.get("ES_USERNAME")
	es_password = env.get("ES_PASSWORD")
	es_api_key = env.get("ES_API_KEY")

	has_basic_auth = bool(es_username and es_password)
	has_api_key = bool(es_api_key)
	if not (has_basic_auth or has_api_key):
		raise ValueError("Provide ES_API_KEY or both ES_USERNAME and ES_PASSWORD.")

	candidates_csv = env.get("RECON_TIME_FIELD_CANDIDATES", "@timestamp,timestamp,event_time,time,ts")
	candidates = [item.strip() for item in candidates_csv.split(",") if item.strip()]

	return AppConfig(
		es_host=es_host,
		es_port=int(env.get("ES_PORT", "9200")),
		es_verify_certs=_parse_bool(env.get("ES_VERIFY_CERTS", "false"), default=False),
		es_username=es_username,
		es_password=es_password,
		es_api_key=es_api_key,
		app_default_index=env.get("APP_DEFAULT_INDEX") or None,
		app_session_dir=env.get("APP_SESSION_DIR", "app/sessions"),
		recon_sample_doc_limit=int(env.get("RECON_SAMPLE_DOC_LIMIT", "5")),
		recon_timeout_seconds=int(env.get("RECON_TIMEOUT_SECONDS", "30")),
		recon_time_field_candidates=candidates,
	)

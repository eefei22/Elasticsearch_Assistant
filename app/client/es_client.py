from __future__ import annotations

from urllib.parse import urlparse

from elasticsearch import Elasticsearch

from app.client.config import AppConfig, load_config


def _build_base_url(es_host: str, es_port: int) -> str:
	"""Build a usable ES base URL from host + port settings."""
	parsed = urlparse(es_host)
	if parsed.scheme:
		if parsed.port is not None:
			return es_host.rstrip("/")
		return f"{es_host.rstrip('/')}:{es_port}"
	return f"http://{es_host.rstrip('/')}:{es_port}"


def create_es_client(
	config: AppConfig | None = None,
	*,
	dotenv_path: str = ".env",
) -> Elasticsearch:
	"""Create an Elasticsearch client using app configuration."""
	resolved = config or load_config(dotenv_path=dotenv_path)
	base_url = _build_base_url(resolved.es_host, resolved.es_port)

	kwargs: dict[str, object] = {
		"verify_certs": resolved.es_verify_certs,
		"request_timeout": resolved.recon_timeout_seconds,
	}
	if resolved.es_api_key:
		kwargs["api_key"] = resolved.es_api_key
	else:
		kwargs["basic_auth"] = (resolved.es_username or "", resolved.es_password or "")

	return Elasticsearch(base_url, **kwargs)


def check_es_connection(client: Elasticsearch) -> dict:
	"""Return cluster info to validate connectivity and auth."""
	return client.info()

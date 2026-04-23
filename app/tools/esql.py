from __future__ import annotations

from elasticsearch import Elasticsearch


def _quote_identifier(identifier: str) -> str:
	"""Quote ES|QL identifiers safely using backticks."""
	escaped = identifier.replace("`", "``")
	return f"`{escaped}`"


def build_sample_docs_query(index_name: str, limit: int = 5) -> str:
	quoted_index = _quote_identifier(index_name)
	return f"FROM {quoted_index} | LIMIT {int(limit)}"


def build_time_coverage_query(index_name: str, timestamp_field: str) -> str:
	quoted_index = _quote_identifier(index_name)
	quoted_ts = _quote_identifier(timestamp_field)
	return f"FROM {quoted_index} | STATS min_ts = MIN({quoted_ts}), max_ts = MAX({quoted_ts})"


def run_esql(client: Elasticsearch, query: str) -> dict:
	"""Execute ES|QL query through the official API (with compatibility fallback)."""
	try:
		return client.esql.query(query=query)
	except AttributeError:
		return client.perform_request("POST", "/_query", body={"query": query})

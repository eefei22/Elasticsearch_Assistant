from __future__ import annotations

from typing import Any

from elasticsearch import Elasticsearch


def list_indices(client: Elasticsearch, pattern: str = "*", include_system: bool = False) -> list[str]:
	"""List index names, excluding dot-prefixed system indices by default."""
	if include_system:
		aliases = client.indices.get_alias(index=pattern)
		return sorted(list(aliases.keys()))

	# Prefer server-side exclusion to avoid system-index warnings when possible.
	exclusion_pattern = pattern if pattern != "*" else "*,-.*"
	try:
		aliases = client.indices.get_alias(index=exclusion_pattern)
		return sorted(name for name in aliases.keys() if not name.startswith("."))
	except Exception:
		# Fallback for clusters that do not support exclusion pattern syntax.
		aliases = client.indices.get_alias(index=pattern)
		return sorted(name for name in aliases.keys() if not name.startswith("."))


def get_index_info(client: Elasticsearch, index_name: str) -> Any:
	"""Get index metadata for a target index."""
	return client.indices.get(index=index_name)


def get_mapping(client: Elasticsearch, index_name: str) -> Any:
	"""Get mapping definitions for a target index."""
	return client.indices.get_mapping(index=index_name)


def get_field_caps(client: Elasticsearch, index_name: str, fields: str = "*") -> Any:
	"""Get field capabilities for all fields in the target index."""
	return client.field_caps(index=index_name, fields=fields)


def get_count(client: Elasticsearch, index_name: str) -> Any:
	"""Get document count from count API."""
	return client.count(index=index_name)

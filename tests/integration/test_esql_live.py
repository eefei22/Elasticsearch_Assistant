from __future__ import annotations

import os

import pytest

from app.client.config import load_config
from app.client.es_client import create_es_client
from app.tools.esql import build_sample_docs_query, run_esql


@pytest.fixture(scope="module")
def live_client():
	config = load_config()
	client = create_es_client(config)
	try:
		client.info()
	except Exception as exc:  # pragma: no cover - integration skip path
		pytest.skip(f"Cannot connect to Elasticsearch: {exc}")
	return client


@pytest.fixture(scope="module")
def target_index() -> str:
	index_name = os.getenv("APP_DEFAULT_INDEX", "").strip()
	if not index_name:
		pytest.skip("Set APP_DEFAULT_INDEX in environment to run live ES|QL tests.")
	return index_name


def test_run_esql_sample_docs_live(live_client, target_index: str) -> None:
	query = build_sample_docs_query(target_index, limit=3)
	result = run_esql(live_client, query)

	# ES|QL shape varies slightly by cluster/version; rows/columns are standard anchors.
	assert "columns" in result
	assert "values" in result
	assert isinstance(result["values"], list)

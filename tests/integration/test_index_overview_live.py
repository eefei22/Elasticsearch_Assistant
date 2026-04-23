from __future__ import annotations

import os

import pytest

from app.client.config import load_config
from app.client.es_client import create_es_client
from app.tools.index_overview import (
	get_count,
	get_field_caps,
	get_index_info,
	get_mapping,
	list_indices,
)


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
		pytest.skip("Set APP_DEFAULT_INDEX in environment to run live index tests.")
	return index_name


def test_list_indices_returns_list(live_client) -> None:
	indexes = list_indices(live_client)
	assert isinstance(indexes, list)


def test_get_index_info_live(live_client, target_index: str) -> None:
	info = get_index_info(live_client, target_index)
	assert target_index in info


def test_get_mapping_live(live_client, target_index: str) -> None:
	mapping = get_mapping(live_client, target_index)
	assert target_index in mapping
	assert "mappings" in mapping[target_index]


def test_get_field_caps_live(live_client, target_index: str) -> None:
	caps = get_field_caps(live_client, target_index)
	assert "fields" in caps


def test_get_count_live(live_client, target_index: str) -> None:
	count = get_count(live_client, target_index)
	assert "count" in count
	assert isinstance(count["count"], int)

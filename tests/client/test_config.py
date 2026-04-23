import pytest

from app.client.config import load_config


def test_load_config_with_basic_auth() -> None:
	env = {
		"ES_HOST": "https://localhost",
		"ES_PORT": "9200",
		"ES_VERIFY_CERTS": "false",
		"ES_USERNAME": "elastic",
		"ES_PASSWORD": "secret",
		"RECON_TIME_FIELD_CANDIDATES": "@timestamp,timestamp,ts",
	}

	config = load_config(env_override=env)

	assert config.es_host == "https://localhost"
	assert config.es_port == 9200
	assert config.es_username == "elastic"
	assert config.es_password == "secret"
	assert config.es_api_key is None
	assert config.recon_time_field_candidates == ["@timestamp", "timestamp", "ts"]


def test_load_config_with_api_key() -> None:
	env = {
		"ES_HOST": "https://localhost",
		"ES_API_KEY": "abc123",
	}

	config = load_config(env_override=env)
	assert config.es_api_key == "abc123"


def test_load_config_raises_when_missing_host() -> None:
	env = {
		"ES_USERNAME": "elastic",
		"ES_PASSWORD": "secret",
	}

	with pytest.raises(ValueError, match="ES_HOST is required"):
		load_config(env_override=env)


def test_load_config_raises_when_no_auth_method_provided() -> None:
	env = {
		"ES_HOST": "https://localhost",
	}

	with pytest.raises(ValueError, match="Provide ES_API_KEY or both ES_USERNAME and ES_PASSWORD"):
		load_config(env_override=env)

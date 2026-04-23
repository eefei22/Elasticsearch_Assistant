from __future__ import annotations

from dataclasses import dataclass, field
from collections.abc import Iterable, Mapping, Sequence
from typing import Any, Protocol, TypeGuard, runtime_checkable


@runtime_checkable
class _SupportsToDict(Protocol):
	def to_dict(self) -> Any:
		...


@runtime_checkable
class _SupportsItems(Protocol):
	def items(self) -> Iterable[tuple[Any, Any]]:
		...


def _has_to_dict(value: object) -> TypeGuard[_SupportsToDict]:
	return isinstance(value, _SupportsToDict)


def _has_items(value: object) -> TypeGuard[_SupportsItems]:
	return isinstance(value, _SupportsItems)


def _json_safe(value: Any) -> Any:
	"""Convert common Elasticsearch payload shapes into plain JSON-safe values."""
	if isinstance(value, Mapping):
		return {str(key): _json_safe(item) for key, item in value.items()}
	if isinstance(value, tuple):
		return [_json_safe(item) for item in value]
	if isinstance(value, list):
		return [_json_safe(item) for item in value]
	if isinstance(value, set):
		return [_json_safe(item) for item in sorted(value, key=repr)]
	if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
		return [_json_safe(item) for item in value]
	if _has_to_dict(value):
		return _json_safe(value.to_dict())
	if _has_items(value):
		return _json_safe(dict(value.items()))
	if isinstance(value, (str, int, float, bool)) or value is None:
		return value
	return str(value)


@dataclass
class StepResult:
	"""Standardized envelope for each reconnaissance step."""

	ok: bool
	error_message: str | None = None
	raw: Any = None
	summary: dict[str, Any] = field(default_factory=dict)
	skipped: bool = False

	@classmethod
	def success(cls, raw: Any = None, summary: dict[str, Any] | None = None) -> "StepResult":
		return cls(ok=True, raw=raw, summary=summary or {}, skipped=False)

	@classmethod
	def failure(cls, error_message: str, raw: Any = None) -> "StepResult":
		return cls(ok=False, error_message=error_message, raw=raw, summary={}, skipped=False)

	@classmethod
	def skipped_step(cls, reason: str) -> "StepResult":
		return cls(ok=False, error_message=reason, raw=None, summary={}, skipped=True)

	def to_dict(self) -> dict[str, Any]:
		return {
			"ok": self.ok,
			"error_message": self.error_message,
			"raw": _json_safe(self.raw),
			"summary": _json_safe(self.summary),
			"skipped": self.skipped,
		}

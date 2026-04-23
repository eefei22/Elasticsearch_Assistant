from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from app.models.step_result import StepResult


@dataclass
class SessionRecord:
	"""Top-level structured output for one reconnaissance run."""

	index: str
	explored_at: str
	steps: dict[str, StepResult] = field(default_factory=dict)

	@classmethod
	def new(cls, index: str, explored_at: str | None = None) -> "SessionRecord":
		timestamp = explored_at or datetime.now(timezone.utc).isoformat()
		return cls(index=index, explored_at=timestamp)

	def add_step(self, step_name: str, result: StepResult) -> None:
		self.steps[step_name] = result

	def to_dict(self) -> dict[str, Any]:
		return {
			"index": self.index,
			"explored_at": self.explored_at,
			"steps": {name: result.to_dict() for name, result in self.steps.items()},
		}

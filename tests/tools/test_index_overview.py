from app.tools.index_overview import list_indices


class _FakeIndices:
	def __init__(self) -> None:
		self.calls: list[str] = []

	def get_alias(self, index: str):
		self.calls.append(index)
		if index == "*,-.*":
			return {
				"bsn-staging": {},
				"penril-httpd-logs": {},
			}
		if index == "*":
			return {
				".kibana_9.3.3_001": {},
				"bsn-staging": {},
			}
		raise ValueError("Unexpected pattern")


class _FakeClient:
	def __init__(self) -> None:
		self.indices = _FakeIndices()


def test_list_indices_excludes_dot_indices_by_default() -> None:
	client = _FakeClient()

	indices = list_indices(client)

	assert indices == ["bsn-staging", "penril-httpd-logs"]
	assert client.indices.calls[0] == "*,-.*"


def test_list_indices_can_include_system_indices() -> None:
	client = _FakeClient()

	indices = list_indices(client, include_system=True)

	assert indices == [".kibana_9.3.3_001", "bsn-staging"]
	assert client.indices.calls == ["*"]

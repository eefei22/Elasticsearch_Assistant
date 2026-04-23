from __future__ import annotations

import warnings
import urllib3
from elastic_transport import SecurityWarning
from urllib3.exceptions import InsecureRequestWarning
warnings.filterwarnings("ignore", category=SecurityWarning)
warnings.filterwarnings("ignore", category=InsecureRequestWarning)
urllib3.disable_warnings(InsecureRequestWarning)


from pathlib import Path
import sys

if __package__ in {None, ""}:
	sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.client.config import load_config
from app.client.es_client import create_es_client
from app.controller.reconnaissance import run_and_render
from app.tools.index_overview import list_indices


def _prompt_for_index(indices: list[str]) -> str:
	print("Available indices:")
	for position, index_name in enumerate(indices, start=1):
		print(f"{position}. {index_name}")

	while True:
		choice = input("Select an index by number or exact name: ").strip()
		if not choice:
			print("Please enter a selection.")
			continue

		if choice.isdigit():
			selected_position = int(choice)
			if 1 <= selected_position <= len(indices):
				return indices[selected_position - 1]

		if choice in indices:
			return choice

		print("Invalid selection. Enter a valid number or exact index name.")


def main() -> int:
	config = load_config()
	client = create_es_client(config)
	indices = list_indices(client)

	if not indices:
		print("No indices found.")
		return 1

	selected = _prompt_for_index(indices)
	print()
	print(f"Selected index: {selected}")
	print()
	print(run_and_render(selected, config=config, client=client), end="")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())

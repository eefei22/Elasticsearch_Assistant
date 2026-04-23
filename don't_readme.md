## Application Scripts (Workflow-Ordered)

| Order | Script | Role in Workflow | Functional Requirements Covered |
|---|---|---|---|
| 1 | app/main.py | App entrypoint that lists indices, selects a target, and prints the overview | - Starts the workflow from a single CLI entrypoint - Chooses the active index deterministically - Emits the final human-readable overview |
| 2 | app/client/config.py | Load and validate runtime settings from .env / env vars | - Reads connection and recon settings deterministically - Validates host and auth requirements before runtime calls |
| 3 | app/client/es_client.py | Construct Elasticsearch client from validated config | - Builds consistent endpoint URL from host/port - Applies auth mode (API key or basic auth) - Supports connection validation via cluster info |
| 4 | app/controller/reconnaissance.py | Orchestrate the fixed reconnaissance pack and persist session output | - Runs the first exploration pack in order - Preserves partial success and skipped steps - Saves a session record for later reuse |
| 5 | app/tools/index_overview.py | Thin wrappers for index reconnaissance APIs | - Lists available indices - Retrieves index info, mappings, field capabilities, and document count |
| 6 | app/tools/esql.py | ES|QL query helpers and executor | - Builds deterministic sample/time-coverage queries - Executes ES|QL via official API with compatibility fallback |
| 7 | app/models/normalizers.py | Pure normalization utilities for raw Elasticsearch payloads | - Flattens mapping fields and computes type counts - Summarizes field capabilities - Infers candidate timestamp field for optional time coverage |
| 8 | app/models/step_result.py | Standard step output envelope used by all reconnaissance steps | - Enforces step status shape (ok, error_message, raw, summary, skipped) - Supports partial success behavior |
| 9 | app/models/session_record.py | Canonical session object for one reconnaissance run | - Stores target index and exploration timestamp - Stores per-step outputs for later persistence/rendering |
| 10 | app/session_store/json_store.py | Persist and reload reconnaissance sessions as JSON | - Writes one deterministic JSON file per run - Uses filesystem-safe filenames - Supports later replay or inspection |
| 11 | app/renderers/overview_renderer.py | Render the session record as a human-readable overview | - Prints workflow sections in a stable order - Shows success, skipped, and warning states clearly |

## Test Scripts

| Order | Script | Test Scope | Functional Requirements Verified |
|---|---|---|---|
| 1 | tests/models/test_step_result.py | Unit tests | - Step envelope defaults and constructor helpers are deterministic |
| 2 | tests/models/test_session_record.py | Unit tests | - Session record stores expected top-level keys and step entries |
| 3 | tests/models/test_normalizers.py | Unit tests | - Mapping/type summaries and timestamp inference are deterministic |
| 4 | tests/client/test_config.py | Unit tests | - Config parsing/validation handles valid and invalid env combinations |
| 5 | tests/session_store/test_json_store.py | Unit tests | - Session filename generation and JSON persistence are deterministic |
| 6 | tests/renderers/test_overview_renderer.py | Unit tests | - Overview rendering includes the expected workflow sections |
| 7 | tests/controller/test_reconnaissance.py | Unit/integration-style tests with a stub client | - The fixed pack runs in order - Partial summary data is recorded - Sessions are persisted |
| 8 | tests/integration/test_index_overview_live.py | Live integration tests (real ES) | - Index listing/info/mapping/field_caps/count wrappers execute against deployed cluster |
| 9 | tests/integration/test_esql_live.py | Live integration tests (real ES) | - ES|QL sample query execution works against deployed cluster |

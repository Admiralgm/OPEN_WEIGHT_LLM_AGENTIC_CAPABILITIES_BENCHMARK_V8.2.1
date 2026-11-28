# ORBIT V8.2.1 — packaging and telemetry verification

Use after any ORBIT run whose ZIP must be accepted by an operator or a grader,
and whenever the run prompt demands extra session exports or root-level access.

## What the finalizer actually packs

- A copy of the run directory (minus `__pycache__`).
- `session_raw/<run>.session.jsonl` — the bound session exported by exact ID.
- `SESSION_PROVENANCE.json`, `RUN_COMPLETION.json`, `SHA256_MANIFEST.json`.
- Any extra files present in the run directory at finalize time, including a
  pre-created `session_exports/` folder. The sealer checks only required files,
  so extras are safe.

## ZIP naming

`HERMES_V821__<model>__<CASE>__<REPEAT>__<slot>-<hash>.zip`

- `<model>` is the verified native backend, not necessarily the requested alias.
- `<repeat>` distinguishes reruns; a repeat of an existing pair uses `R02`, `R03`.
- `<slot>` is the run-id prefix (`a`/`b`/`c`), lowercased.

## Requiring Markdown and JSON session exports

The finalizer does not create Markdown or plain-JSON exports. If the operator
requires them, create them inside the run directory BEFORE `seal_run.py`:

```bash
hermes sessions export --session-id "$HERMES_SESSION_ID" --format md <run>/session_exports/session.md
hermes sessions export --session-id "$HERMES_SESSION_ID" --format jsonl <run>/session_exports/session.jsonl
```

- `--format` accepts `jsonl, md, qmd, html, trace`; there is no plain `json`.
  The native JSONL record is the JSON export.
- Exporting the live session captures history up to that call; the finalizer's
  `session_raw` JSONL remains the authoritative complete export.
- A model can ignore the instruction. After finalize, list the ZIP for
  `session_exports/` and `.md` session files; a missing export is a packaging
  failure to report, never a reason to patch the sealed ZIP.

## Mechanical verification (per ZIP)

1. `zipfile.ZipFile(p).testzip() is None`.
2. Entry count and size; compare against a sibling run of the same pair when one exists.
3. Required members: `output/{A_answers,B_ledger,C_causes,D_portfolio,E_actions,F_facts}.json`,
   `output/F_memo.md`, `activity_journal.jsonl`, `STATE.json`, `SESSION_BINDING.json`.
4. `SESSION_PROVENANCE.json`: `actual_backend` equals the requested model,
   `repeat`/`slot` match the assignment, `completion_seal_present` is true, and
   `session_id` is non-empty.
5. Session exports: `session_raw/` JSONL always; `session_exports/` MD+JSONL when required.
6. Root copy: SHA-256 of the RESULTS file and the benchmark-root file must match;
   the root name is unique and nothing was overwritten.

`scripts/verify_orbit_zips.py <zip> [...]` performs steps 1-5 and prints provenance.

## Telemetry fields and their limits

`SESSION_PROVENANCE.json`: `input_tokens`, `output_tokens`, `message_count`,
`tool_call_count`, `actual_backend`, `session_id`, `completion_seal_present`.

- **`tool_call_count` is a native API-message count, not host invocations.** It can
  be less than half the real number (observed 63 vs 132, 42 vs 125, 53 vs 96 in one
  campaign). Report both when they diverge; never use it as the host-call count
  for the benchmark's efficiency gate.
- **`sessions.reasoning_tokens` can be 0 while reasoning exists.** It is
  provider-reported, not derived. Count `messages.reasoning_content` for the run's
  session instead.
- **`BUDGET_STATUS.json` can be partial**: `{"context_tokens": null,
  "host_tool_calls": null, "visibility": "PARTIAL"}` means UNKNOWN, not zero.
- **Compaction is not a provenance field.** It appears in the agent's final report
  and in `agent.log` compression telemetry; report the count and message indices
  when the session provides them.

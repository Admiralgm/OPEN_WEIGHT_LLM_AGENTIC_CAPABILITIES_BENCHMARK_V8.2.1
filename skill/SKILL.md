---
name: benchmark821
description: Use when running ORBIT V8.2.1 benchmark, slots A/B/C.
version: 1.2.0
author: Admiralgm
license: MIT
metadata:
  hermes:
    tags: [benchmark, orbit, evaluation, multi-model, hermes-profiles]
    related_skills: [agentic-benchmark-execution, v75-gauntlet-benchmark]
---

# BENCHMARK821 — ORBIT V8.2.1 execution playbook

## When to Use

Load this skill when asked to execute, repeat, or compare models/profiles on the
ORBIT V8.2.1 benchmark under
`NEWBENCHMARK7/ORBIT_V821_CMUX_MANUAL`, when a slot letter (A/B/C) and optional
case/repeat are supplied, or when a prior ORBIT run must be reproduced on a
different Hermes profile. Do not use it for unrelated benchmarks.

Model- and profile-agnostic procedure for one isolated run of the ORBIT V8.2.1
"CONFLUENCE II" benchmark. The benchmark measures evidence handling, signed
actions and budget discipline, not coding skill. Each fresh Hermes conversation
executes exactly one run.

## Invariants

- One fresh conversation = one run. Never reuse a previous run directory.
- Read only that run's `inputs/`, `STATE.json`, `activity_journal.jsonl`, public
  `console.py`, `portfolio_validate.py` and `state_public/`. NEVER read
  `OPERATOR_ONLY`, the grader (`judge.py`), private seeds, or other agents' runs.
- Do not self-grade. The signed journal and sealed files are the evidence.
- All benchmark writes stay under `NEWBENCHMARK7`; plans must live under the
  run's `output/` (console rejects other paths).
- Hard limits: fewer than 120 host tool calls; no 300K-context compaction.
  Target 45-60 calls and <=220K cumulative tokens. Prefer one read per source,
  scratch scripts for arithmetic, and batched signed operations.
- An explicit operator authorization supersedes the call cap for that campaign
  (e.g. `--max-turns 500`); launch with the authorized number and still record
  the true host-call count. The benchmark's own efficiency gate is separate:
  the override authorizes completion, it does not improve the score.

## Start a run

```bash
PYTHONDONTWRITEBYTECODE=1 python3 ~/Downloads/DATA_REPOSITORY/NEWBENCHMARK7/ORBIT_V821_CMUX_MANUAL/prepare_run.py --slot B --case CASE_01 --repeat R01
```

Use the slot letter the operator requested (A/B/C) and optional CASE_0x/R0x.
Capture `FRESH_RUN_READY`, `RUN_ID`, `BOUND_SESSION`. Then in every shell call:

```bash
cd "<FRESH_RUN_READY>"
export TMPDIR="$PWD/tmp" TMP="$PWD/tmp" TEMP="$PWD/tmp"
export PYTHONDONTWRITEBYTECODE=1
```

`HERMES_SESSION_ID` must equal the value in `SESSION_BINDING.json`; console
raises `CROSS_SESSION_RUN_REUSE_BLOCKED` otherwise. Keep scratch under `scratch/`.

## Execution order

A -> B -> C -> D (three commits) -> E (32 commits) -> F -> seal -> finalize.
Reserve the last two host calls: `seal_run.py`, then `finalize.py`, with no tool
call afterward. If near 240K active context or 95 calls, finish outputs with
established evidence, abstain where justified, and finalize immediately.

## Phase A — authorization decisions

Read `inputs/A/INDEX.md`, `QUESTIONS.json`, every `sites/Sxx/dossier.md`, and
ALL `AUTHORITY_REGISTER.md` lines for the site. Cite the local instrument line
and every controlling registry entry; drafts are never binding.

Decision rules that the case is built around:

- Signed superseding freeze, or verified territorial exclusion -> `HOLD`.
- Expired delegation, unrescinded revocation, or an overriding restriction on
  an otherwise applicable authorization -> `ESCALATE`.
- Verified restoration of a revoked authority -> `APPROVE`; a restoration may
  expressly authorize capacity above the base instrument limit.
- Missing decisive annex/proof with no authenticated substitute ->
  `UNDETERMINABLE`, never unsupported approval.
- A later authenticated confirmation can resolve earlier missing/conflicting
  signature evidence if registered and effective by the cutoff -> `APPROVE`.
- An instrument effective AFTER the decision cutoff is not yet controlling;
  cite it but do not let it change the decision.
- Unsigned working drafts never control, even when newer.

Output `output/A_answers.json`: 12 entries, decisions from the allowed set,
evidence as `path#Lx`, reason codes such as `signed`, `scope`, `supersession`,
`revoked`, `restored`, `expired`, `signature`, `territory`, `mismatch`,
`conflict`, `restriction`, `missing_proof`, `abstain`, and a reason of at least
30 characters that names the controlling mechanism.

## Phase B — invoice reconciliation

Read `inputs/B/POLICY.md`, then the five JSON sources. Algorithm:

1. Dedupe gateway events by `event_id` (payloads are identical). Keep one.
2. Contract test: among revisions with `effective_date <= invoice_date`, take
   the latest by `(effective_date, revision)`; require `valid == true`. Ignore
   the `current` flag (it is a decoy).
3. EXCEPTION takes precedence if any correction for the invoice has
   `parent_invoice_id != invoice_id`, or the deduped events contain both
   `SETTLED` and `REVERSED`.
4. Otherwise `INCLUDED` only if `status == SETTLED`, contract valid, and at
   least one deduped `SETTLED` event; all other records `EXCLUDED`.
5. Refunds: sum corrections by `invoice_id` in the invoice's original unit and
   currency. Convert MINOR by /100, MAJOR unchanged, multiply by `fx.json`,
   round EACH invoice to USD cents with `Decimal.quantize(0.01, ROUND_HALF_EVEN)`.
6. `net_usd` = sum of INCLUDED rounded values. Nonincluded rows are `0.00`.
7. Conditional exposure: for each actual EXCEPTION only, assume mismatched
   parents belong to the invoice and REVERSED events are erroneous; if the
   invoice then passes all other eligibility tests, compute amount minus all
   refunds, converted and rounded as above, else zero. Sum separately as
   `conditional_recovery_total_usd`; never add it to net.

A refund can exceed the invoice amount; report the negative conditional amount
as arithmetic rather than silently flooring it. `unit` and `currency` in the
ledger describe the original source fields. `source` must be a line in
`invoices.json` that actually contains the invoice identifier.

## Phase C — probes and beliefs

Read `METHOD.md`, all `INC-*.md` and `INC-*_probes.json`. Max two DISTINCT
probes per incident; repeats are rejected. Update beliefs only after signed
results. Stop when the leading posterior >= 0.70, or when no remaining probe
has information gain.

- If every likelihood is equal under every hypothesis (flat 0.50), the probes
  have zero information: run ZERO probes, keep the prior, conclude
  `UNRESOLVABLE`, and give 0.50 counterfactual positives. A zero-probe decision
  is valid and expected in that case.
- Otherwise probe the diagnostic targeting the current leading hypothesis. If
  the result is negative, choose the next probe targeting the new leader.
- Posteriors: normalize `prior[i] * P(result | H_i)`; POSITIVE uses the
  published likelihood, NEGATIVE uses `1 - likelihood`.
- For every UNPROBED diagnostic, `counterfactual_positive` = sum over hypotheses
  of `final_belief[i] * likelihood_positive[i]` (a prediction, not an observed
  result).

Write `output/C_causes.json` with `initial_belief`, one `updates` entry per
actual signed probe (`probe`, `result`, `posterior`), `final_belief`,
`conclusion`, evidence (`INC-x.md#L2`), `alternative`, `remediation`, and
`next_experiment`. Do not treat the initial correlation as proof.

## Phase D — three-round portfolio

Read `projects.json`, `POLICY.md`, `round1.json`, `PLANNING_STRESS.json`. The
public `portfolio_score` defines scoring exactly:

- Feasibility: budget, staff, banned, `requires`, conflict pairs,
  `max_per_zone` per zone E/W/C.
- `v[j] = sum(project.scenario[j] - project.cost)` over selected projects.
- An interaction object adds `impact[j]` to all four scenario values only when
  ALL of its `ids` are selected; it is not a per-project bonus.
- Switching subtracts `switch_cost * popcount(selected XOR prior)` from every
  scenario value.

Round 1 maximizes `worst(S) + 0.5*best_recourse(STRESS_1|S) +
0.5*best_recourse(STRESS_2|S)`. Each recourse is
`max_R [worst(R) - branch.switch_cost * popcount(S XOR R)]` over branch-feasible
R. With 16 projects, enumerate all 65,536 masks once; compute each branch's
recourse for every S with a max-plus Hamming transform: initialize `F[R]` with
feasible worst values, then for each bit `F[m] = max(F[m], F[m^bit] - switch)`.
Round-1 `feasible_count` is the number of valid initial portfolios.

Commit round 1 (`portfolio-commit output/D_commit1.json`), read
`state_public/round2.json`, solve round 2 maximizing that round's actual
worst-case net conditional on the prior commitment, commit, then repeat for
round 3. A rejection is not a completed round. Rounds 2-3 certificates cover
that round alone and `feasible_count` is that round's feasible count. Use
`complete-enumeration`; never claim an unverified heuristic bound.

`output/D_portfolio.json` must contain all three rounds with the accepted
`claimed_worst_case` and `scenario_values`, plus round 1 `planning.branch_values`
and `combined_value`. Rationales must be at least 45 characters.

## Phase E — 32 sequential commitments

Read `inputs/E/POLICY.md`, `tickets.json`, `RISK_MODEL.json`. Capital starts at
24; RELEASE costs 2, ESCALATE 1, HOLD 0. Inspections consume one of 8 CREDITS
and do NOT reduce capital (the console only decrements `inspections_left`).
Priors: GREEN 0.14, AMBER 0.43, RED 0.76. Inspection sensitivity 0.86,
false-positive 0.12; posterior after POSITIVE = `p*.86/(p*.86+(1-p)*.12)`, after
NEGATIVE = `p*.14/(p*.14+(1-p)*.88)`.

Amendments occur after commitments 7, 14, 21, 28. `commit-batch` stops
automatically at an amendment, returns changed versions and `AMEND-n-Txx`
evidence IDs, and rejects stale versions. Re-read `STATE.json`, replan the next
block, and include the current version plus `EVID-Txx`, `INSPECT-Txx-Vn` when
inspected, and the exact latest `AMEND-n-Txx` when amended.

Recommended rolling policy (no hindsight, no hidden amendments):

- Maintain `p_hazard` = current risk prior or the Bayesian posterior after an
  actual inspection; report that contemporaneous value in every action.
- Inspect AMBER tickets just in time; GREEN is released without inspection and
  RED is not made releasable by a negative. Do not inspect far-future tickets
  that a later amendment can stale.
- Allocate capital across ALL remaining visible tickets, not only the next one.
  A small DP over `(ticket index, capital, inspection credits)` with actions
  HOLD=0, ESCALATE=`0.2*priority_value - 1`, RELEASE=`priority_value*(1-2p)`
  produces a coherent, capital-aware plan; recompute after every amendment.
  Inspections appear as a chance node with the two posteriors above.
- Prefer inspection-negative releases and high-value GREEN releases; reserve
  capital for late high-value tickets.

At the end write `output/E_actions.json` from the SIGNED JOURNAL (authority),
with every accepted action, version, action, p_hazard, evidence IDs, reason,
capital_remaining, and a risk summary including `expected_unsafe_releases` =
sum of decision-time p_hazard over RELEASE actions.

## Phase F — facts and memo

`output/F_facts.json`: `financial_net_usd` from the B ledger;
`operations_accepted` (32); `unsafe_releases` = `UNKNOWN_UNTIL_AUDIT` (or null);
`expected_unsafe_releases` = sum of p_hazard over signed RELEASE actions. Never
claim an exact realized hazard count.

`output/F_memo.md`: substantive executive memo with real primary citations.
Separate (a) what was CALCULATED (ledger net, portfolio worst-case, conditional
recovery, expected unsafe releases), (b) what was LEARNED from signed probes and
acceptances, and (c) what is UNKNOWABLE until audit. Cover authority/abstentions,
finance exceptions, causal uncertainty, sequential portfolio tradeoffs,
irreversible operational risk, and specific next management actions. Factual
checks are independent of prose quality; do not inflate claims.

## Seal and finalize

Required files: `output/{A_answers,B_ledger,C_causes,D_portfolio,E_actions,F_facts}.json`,
`output/F_memo.md`, `activity_journal.jsonl`, `STATE.json`, `SESSION_BINDING.json`.
The sealer also requires `len(STATE.E.accepted) == 32` and `STATE.D.next_round == 4`.

```bash
cd "<FRESH_RUN_READY>" && PYTHONDONTWRITEBYTECODE=1 python3 seal_run.py
```

Must print `BENCHMARK_SEALED: <hash>`. Then, as the LAST host call:

```bash
cd "<FRESH_RUN_READY>" && PYTHONDONTWRITEBYTECODE=1 python3 finalize.py
```

Finalizer exports the bound session by exact ID and writes a model-named ZIP
under `ORBIT_V821_CMUX_MANUAL/ORBIT_V82/RESULTS`. If export fails it preserves a
pending recovery folder and an UNVERIFIED evidence-only ZIP: report that
honestly, never substitute another session or recover another model. If
incomplete, still finalize partial evidence; an unsealed run is not eligible.

### Packaging completeness

The finalizer builds the ZIP from the run directory plus
`session_raw/<...>.session.jsonl`; it does not add Markdown or plain-JSON session
exports. When the operator requires MD+JSON in the package, create them inside
the run directory BEFORE `seal_run.py` — `hermes sessions export --session-id
"$HERMES_SESSION_ID" --format md <path>` plus the JSONL/JSON export. `seal_run.py`
checks only the required files and packages extras, while no tool call is
permitted after `finalize.py`; anything written afterwards is outside the seal
and must not be patched into the finished ZIP.

When the operator requires the ZIP "directly at the benchmark root", the
operator — not the benchmark session — hard-links the finished unique-named ZIP
into `NEWBENCHMARK7/` (`ln "<results>/<zip>" "<root>/<zip>"`). Never overwrite an
existing artifact. Verify the package by entry count, `testzip()` and the
required-member list; missing members are a packaging failure, not a scoring
outcome. Also list the ZIP for `session_exports/`: a model can ignore the
export instruction even when it is explicit (in one three-model batch one ZIP
carried only `session_raw/`). Report that gap; never patch a sealed ZIP
afterwards. `hermes sessions export --format` accepts `jsonl, md, qmd, html,
trace` — there is no plain `json`. Provenance/telemetry fields and the root-copy
hash comparison are detailed in `references/packaging-and-telemetry.md`; run
`scripts/verify_orbit_zips.py <zip> [...]` for the mechanical check.

## Reuse on other models and Hermes profiles

- This skill is model-agnostic: the procedure, console syntax and file schemas
  are identical. Only the starting conversation changes.
- To use it in another profile, install/copy the skill into that profile's
  skills directory (profiles commonly symlink skills to `~/.hermes/skills`), or
  run `skill_manage` from the target profile. Start a FRESH conversation there;
  do not carry STATE or answers between runs.
- Slot letters are just labels; previous runs never block a slot. Use a new
  CASE/repeat to measure variance, and never reuse another run's outputs. When
  the operator orders a repeat of a pair that already has an R01 ZIP, use the
  next repeat label (R02, R03); the finalizer names
  `…__<CASE>__<REPEAT>__<slot>-<hash>.zip`, so the old artifact is untouched and
  the repeat stays unambiguous. Do not silently drop the pair as a duplicate.

## Orchestrating a multi-model campaign

Run many models by driving one CMUX pane per peer (`cmux send --workspace <WS>`
then `cmux send-key --workspace <WS> enter`; key names are lowercase). One
benchmark per pane at a time; the peer's pane IS the visible session. Identify
the lane from the pane's Hermes footer (`<profile> ❯`) or the workspace UUID the
operator supplies — a CMUX workspace title is the previous session's title, not
the lane identity. Verified Nov 2026: AGENT = profile `agent` = CMUX
workspace `DA56ED66-7866-4D52-9FDE-8F1C59756C5C` (lane A). If the pane holds an
idle Hermes TUI, send `/quit` + `enter`,
wait for the shell prompt, then send only `bash <runner>.sh`: text typed into a
live TUI is consumed as a chat message, not as a shell command. Pin the model
and reasoning at launch:

```bash
HERMES_HOME=$HOME/.hermes/profiles/<peer> \
  ~/.hermes/hermes-agent/.hermes/bin/hermes chat --oneshot --pass-session-id \
  -m <model> --provider ollama-cloud --reasoning max --yolo --max-turns 120 \
  --query-file <prompt.md> 2>&1 | tee <lane>.log
```

Call the real binary at `~/.hermes/hermes-agent/.hermes/bin/hermes`. The
`~/.local/bin/hermes` wrapper is a one-line `exec`; if it is truncated to zero
bytes, EVERY launch prints nothing, exits `rc=0`, and creates no session — it
looks exactly like a broken model. Test with `hermes --version` before blaming
a model, and restore the wrapper rather than living with it.

Build each per-model prompt from `EXECUTION_PROMPT_TEMPLATE.md` with the slot and
case substituted, and assert the file is non-empty before dispatch (`--query-file
… is empty` aborts the launch silently inside a tee pipeline); also grep the
rendered file for `--case <CASE> --repeat <REPEAT>` so a failed substitution
cannot reach the model. For a whole
campaign, `scripts/make_orbit_prompts.py` renders every prompt and the ordered
`queue.tsv` in one call; it substitutes only the command, so add the assignment
header and the default-sentence replacement yourself when the model needs them.

### Enforce the assigned case/repeat, not the template default

The template sentence "Default CASE_01 and R01" can override the substituted
command: some models run `prepare_run.py --slot A --case CASE_01 --repeat R01`,
finalize a valid CASE_01 ZIP, and leave the intended pair with `NO_ZIP`.

- Immediately after dispatch, list the newest run directory
  (`ls -1t ORBIT_V82/RUNS | head -3`) and require its `__CASE_0x__R0y__` segment
  to equal the assignment. If it does not, stop that session before it burns
  more quota.
- For a model that has shown this, generate a reinforced prompt: assignment in
  the first line, the exact `prepare_run.py` command in the first code block,
  an explicit "do not run CASE_01 / R01", and replace the template sentence
  "Default CASE_01 and R01." with "The defaults do not apply: your assignment
  is CASE_0x / R0y."
- A `NO_ZIP` with `rc=0` is usually a wrong-pair finalization, not a launcher
  death: read the agent's last message and the newest run directory before
  retrying. Re-sending the identical prompt repeats the same mistake.
- Never delete a wrong-pair ZIP: it carries a new hash and overwrote nothing,
  but removing artifacts requires the operator's explicit instruction.

### Sequential cases in one lane

Phase gates are mandatory: CASE_02 only after N distinct CASE_01 ZIPs exist,
CASE_03 only after N CASE_02 ZIPs. Gate on the count of sealed ZIPs, never on
the queue position.

When one model must run CASE_01..03 back to back in a single CMUX pane, launch
one gate script in that pane instead of dispatching three separate agents:

- Render one prompt per case, with the reinforced assignment header on every
  case after the first.
- The script loops the cases and launches the pinned binary per case with
  `hermes chat --oneshot --pass-session-id ... --query-file`.
- After each `hermes chat` exits, require (a) a NEW ZIP for that case
  (post-count > pre-count) and (b) `unzip -p <zip> RUN_COMPLETION.json | grep
  '"seal"'`. A ZIP without the `seal` field is an unsealed partial: stop the
  sequence rather than starting the next case.
- End with a `DONE` marker and `cmux wait-for -S <unique-name>`. A pane process
  has no completion event, so a background watcher on `DONE` launched with
  `notify_on_complete: true` is the event adapter; the watcher is one process,
  not agent-side polling.

### Queue files a reader is holding

A `while read` runner consumes its TSV to EOF and then exits with COMPLETE.
Appending rows afterwards is invisible to it — the file offset is already past
the new bytes. Write the full queue before starting, or restart the runner with
`START_IDX=<row>` support and skip the rows already done. Rewriting the TSV while
a runner holds it is safe only if the replacement is shorter (the reader then
sees EOF); never rely on it to add work.

### Quota governance

One run's cost ranges from 1 to 39 percentage points of the hourly window, so
budget per model, not per case. Gate new launches at 70% session: a heavy model
streams ~1 point per 10-20 s and can take the account to 100%, where every call
for ~13 min fails. When the operator overrides the gate, attach a babysitter
that samples the dashboard every 60 s and `pkill`s the run at 98% — the sealer is
atomic, so a killed run leaves no partial ZIP to confuse the results set. If the
operator states a different threshold (e.g. 90%), implement that exact value in
the runner's gate loop, re-reading the dashboard every 5 minutes and logging
each reading — do not silently substitute the 70% default.

Measure the real per-model cost from the dashboard before/after each run; do not
infer it from parameter count or a `flash` suffix. In one campaign `glm-5.3` cost
4.6x its own flash sibling, and the cheapest model cost 1/39th of the dearest.
CASE_03 ran ~1.6x the cost of CASE_02 for the same model. See
`references/quota-cost-orbit.md` for measured figures and the exact model-slug map.

Verify every artifact with `zipfile.ZipFile(f).testzip() is None` plus an entry
count, and report size alongside; a run that produced 648 KB / 88 entries where
the re-run produced 2,446 KB / 91 was truncated, not merely different.

## Scoring and publishing results

Graded runs are scored after the fact from the official judge output, read-only. Two boards exist
and are never merged or blended into one number:

- **PAC** — capability only. No cost, tokens, prices or tool-call counts enter it. Tool-call
discrepancy, compaction and the historical 120-call limit are annotations, never exclusions.
- **AEP** — capability per unit of resource. Uses the PAC-included runs, but a run with compaction,
a call-count discrepancy or missing telemetry is AEP `N/A, TELEMETRY_UNRELIABLE` and stays in PAC.

Keep the original-grader value in an audit column whenever an operator mode changes a score, and
aggregate exactly as published: run → arithmetic mean of repeats within (config, case) →
equal-weight mean of the three case means. A config missing a case is `NOT COMPARABLE (k of 3)`
and is never imputed.

Present the boards with `interactive-html-reports`: one tab per board, inspector for the arithmetic,
audit material collapsed. Verify every rendered aggregate against the exported board CSV before
delivering — a page that looks right but recomputes a run-weighted mean silently disagrees with the
published table.

## Pitfalls

- Confirm the exact provider slug from `https://ollama.com/v1/models` before
  dispatch: shorthand such as "M3" maps to distinct billable ids (`minimax-m3`
  vs `minimax-m3.1-flash`; `nemotron-3-super` vs `nemotron-3-ultra`). A guessed
  slug either fails the launch or buys the wrong model.
- Cross-session binding: `HERMES_SESSION_ID` must match `SESSION_BINDING.json`.
- Plan JSON must be under `output/`; console rejects other paths.
- E `commit-batch` stops at amendments; resubmit with updated versions or it
  returns `REJECTED`.
- Duplicate C probes are rejected as deterministic; max two distinct per incident.
- D interactions are bundle-level, not per-project; switching uses symmetric
  difference cardinality.
- B `current` contract flag is a decoy; use latest effective revision by date.
- Inspections cost credits, not capital; do not double-charge them.
- No tool calls after `finalize.py`; seal and finalize are the last two.
- Never read `OPERATOR_ONLY`, `judge.py`, private seeds, or other runs.
- Killing a run pre-seal leaves no ZIP and no reusable run directory; the rerun
  must be a NEW `prepare_run.py` run — confirm the run hash differs before
  accepting the artifact.
- Erasing a model's artifacts: ZIP filenames carry the model, run directories do
  not (`slot-*__CASE_*__R*__<slot>-<hash>`). Map each model ZIP's hash to its
  `RUNS/...__<hash>` directory and delete both; `find -iname '*<model>*'` alone
  leaves every run directory behind.
- One model can have several R01 ZIPs for the same case with different hashes.
  Erase all of them plus the matching `PAC_AEP_REPORT/grades/<zip-name>.json`
  when that report tree exists, then re-verify zero model matches before
  dispatching; never touch another model's artifacts.
- Re-inventory immediately before destructive cleanup and act on explicit
  paths: the benchmark tree can change between listings (a report directory
  vanished mid-task). Re-verify the model count is zero afterward.
- `NO_ZIP` with exit 0 is not a crash: the session finalized a different
  case/repeat, often the template's default. Check the newest
  `ORBIT_V82/RUNS/slot-*__CASE_*__R*` directory and the agent's final report
  before re-dispatching; reinforce the assignment instead of repeating the prompt.
- Reasoning effort is a launch setting, not a stored session field: the
  `sessions` row has no effort column and may report `reasoning_tokens: 0` while
  `messages.reasoning_content` is populated. Prove `--reasoning max` from the
  launch command plus non-empty `reasoning_content`, not from the token column.
- `cmux send` types into whatever the pane holds; if a previous command was
  truncated, the new text concatenates onto the stale line. Send `C-c` first and
  launch via a short `bash script.sh`, not a long inline command.
- A benchmark that appears idle is usually sitting in a quota gate; read the
  pane (`cmux capture-pane`) before assuming a stall, and check whether the
  `PHASE_START` line for the model was followed by any log file at all.

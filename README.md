# Open-Weight LLM Agentic Capabilities Benchmark — V8.2.1

**ORBIT V8.2.1 "CONFLUENCE II"** — a six-phase agentic evaluation for open-weight
models, run inside a real agent runtime rather than a chat transcript.

This repository publishes the **execution playbook** for the benchmark: the
procedure an agent must follow to produce a sealed, auditable run. It is written
as a [Hermes Agent](https://hermes-agent.nousresearch.com/) skill and is
model- and profile-agnostic.

> **What this benchmark measures:** evidence handling, authority reasoning under
> conflicting instruments, signed-action discipline, arithmetic correctness, and
> resource budget discipline — **not** coding skill.

---

## Why another agentic benchmark

Most agentic suites reward producing *something*. ORBIT rewards producing the
*right* thing and being able to prove it. Three properties drive the design:

1. **Evidence-bound answers.** Every decision must cite a primary source at line
   precision (`path#Lx`). A correct conclusion reached without a citable
   instrument is not a passing answer.
2. **Signed, irreversible actions.** Operations and portfolio commitments are
   written to an append-only signed journal. Nothing can be silently retracted,
   and a rejection is not a completed round.
3. **Budget as a first-class constraint.** Runs are capped on host tool calls
   and cumulative context, so the agent must choose what *not* to read.

Authority is deliberately adversarial: the corpus contains valid instruments,
expired delegations, unrescinded revocations, unsigned working drafts,
superseding freezes, and registrations effective only *after* the decision
cutoff. "Read everything and average it" fails.

---

## Phases

| Phase | Task | What it scores |
|---|---|---|
| **A** | 12 authorization decisions from site dossiers + a controlling authority register | Correct `APPROVE` / `HOLD` / `ESCALATE` / `UNDETERMINABLE` under supersession, expiry, revocation and missing proof |
| **B** | Invoice reconciliation against a contract-revision ledger | Deduplication, effective-date contract selection, exception precedence, per-item FX rounding, conditional exposure kept separate from net |
| **C** | Root-cause inference from incidents with up to two distinct probes | Information-gain reasoning; correct refusal to probe a flat-likelihood diagnostic; calibrated posteriors |
| **D** | Three-round portfolio selection under budget, staffing, zone and conflict constraints | Optimality under uncertainty with switching costs and branch-dependent recourse |
| **E** | 32 sequential operational commitments with inspections, amendments and finite capital | Contemporaneous risk reporting, capital-aware planning, no hindsight |
| **F** | Facts ledger + executive memo | Separating **calculated** from **learned** from **unknowable-before-audit** |

Later phases consume earlier artifacts: the memo may only cite facts the agent
actually established, and the finalizer refuses to seal a run whose operations
array is incomplete.

---

## Integrity model

- **One fresh conversation = one run.** Run directories are never reused.
- **Session binding.** The console verifies `HERMES_SESSION_ID` against
  `SESSION_BINDING.json` and raises `CROSS_SESSION_RUN_REUSE_BLOCKED` on mismatch.
- **Grader separation.** The agent never reads the judge, private seeds, operator
  notes or other agents' runs. Sealed files are the evidence.
- **Sealed artifacts.** `seal_run.py` emits `BENCHMARK_SEALED: <hash>`; the
  finalizer packages the run directory plus the exact session export as a
  model-named ZIP with a SHA-256 manifest.
- **No post-sealed patching.** Anything written after finalize is outside the
  seal and must not enter the ZIP.

---

## Two boards, never blended

| Board | Includes | Excludes |
|---|---|---|
| **PAC** — capability | Every graded run | Nothing. Cost, tokens, prices and tool-call counts never enter it |
| **AEP** — capability per unit of resource | PAC-included runs with reliable telemetry | Runs with compaction, call-count discrepancy or missing telemetry (`N/A, TELEMETRY_UNRELIABLE`) |

Tool-call discrepancy, context compaction and the historical 120-call limit are
annotations on PAC, never exclusions. Aggregation is published explicitly:
run → arithmetic mean of repeats within (config, case) → equal-weight mean of the
three case means. A configuration missing a case is `NOT COMPARABLE (k of 3)`
and is never imputed.

---

## Repository layout

```
.
├── skill/
│   ├── SKILL.md                          # Full execution playbook (phases A-F, pitfalls)
│   └── references/
│       ├── packaging-and-telemetry.md    # ZIP verification, provenance fields, their limits
│       └── quota-cost-orbit.md           # Measured per-model cost, model slugs, budgeting rules
├── scripts/
│   ├── make_orbit_prompts.py             # Render per-model prompts + ordered lane queue TSV
│   └── verify_orbit_zips.py              # CRC, required members, session exports, provenance
├── LICENSE
└── README.md
```

### `scripts/verify_orbit_zips.py`

Mechanical acceptance check for a finished run package:

```bash
python3 scripts/verify_orbit_zips.py RESULTS/*.zip
```

Validates CRC, the ten required artifacts, session exports, and prints
`actual_backend` / repeat / slot / seal state. Non-zero exit if any package fails.

### `scripts/make_orbit_prompts.py`

Renders one execution prompt per `CASE_0x:model-slug` pair plus a `queue.tsv`
driver row per run:

```bash
python3 scripts/make_orbit_prompts.py --out campaign/ --slot A --repeat R02 \
    --job CASE_02:glm-5.3-flash --job CASE_02:mimo-v2.6-flash
```

---

## Using it as a Hermes skill

```bash
git clone https://github.com/Admiralgm/OPEN_WEIGHT_LLM_AGENTIC_CAPABILITIES_BENCHMARK_V8.2.1.git
cp -R OPEN_WEIGHT_LLM_AGENTIC_CAPABILITIES_BENCHMARK_V8.2.1/skill \
      ~/.hermes/skills/evaluation/benchmark821
```

Then, in a fresh conversation:

```
skill_view(name='benchmark821')
```

The skill expects a benchmark harness checkout at
`~/Downloads/DATA_REPOSITORY/NEWBENCHMARK7/ORBIT_V821_CMUX_MANUAL` (adjust the
path to your installation). The harness, the case corpora, the grader and the
private seeds are **not** part of this repository — this repository is the agent
procedure, not the test content. Publishing the playbook does not publish the
answers.

---

## Scope note

This benchmark is deliberately narrow. It does not test code synthesis, tool
breadth, or long-horizon software delivery. A model that scores well here has
demonstrated that it can read carefully, cite precisely, act irreversibly with
discipline, and stop when the evidence is sufficient. Those are the properties
that matter when an agent is trusted with production decisions — and they are
largely orthogonal to benchmark performance on coding suites.

## License

MIT — see [LICENSE](LICENSE).

## Topics

`agentic-benchmark`, `llm-evaluation`, `open-weight-models`, `evidence-based-reasoning`,
`decision-making-under-uncertainty`, `tool-use`, `hermes-agent`

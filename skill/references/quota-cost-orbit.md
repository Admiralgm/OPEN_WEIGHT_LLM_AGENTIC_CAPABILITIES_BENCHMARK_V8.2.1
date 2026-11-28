# ORBIT V8.2.1 — measured quota cost

Session-percentage consumed per completed run, read from the Ollama dashboard
before/after each run. Use these to budget a campaign; treat them as magnitudes,
not constants (they vary with how much the model reasons).

## CASE_03

| Model | Δ session | Artifact |
|---|---|---|
| kimi-k3.1-pro | +38.7 | 190 KB / 80 entries |
| glm-5.3 | +20.7 | 290 KB / 85 |
| muse-spark-open | +13.3 | 248 KB / 78 |
| mistral-large-4 | ~+6 | 146 KB / 83 |
| glm-5.3-flash | +4.5 | 244 KB / 78 |
| inkling-2-small | +2.1 | 152 KB / 77 |
| mimo-v2.6-pro | ~+2 | 277 KB / 77 |
| deepseek-v4.1-flash | +1.2 | 811 KB / 78 |
| mimo-v2.6-flash | +1.0 | 219 KB / 79 |

## CASE_01

| Model | Δ session |
|---|---|
| kimi-k3.1-pro | +23.5 |
| deepseek-v4.1-flash | +1.6 (CASE_02 figure) |

## CAMPAIGN R02 — lane A (AGENT), Nov 2026

Six sequential runs, slot A, repeat R02, all sealed; session-point deltas and
wall clock measured by bracketing dashboard reads:

| Model | Case | Δ session | Wall clock | Artifact |
|---|---|---|---|---|
| mimo-v2.6-flash | CASE_02 | +1.5 | 14m22 | 247 KB / 81 |
| muse-spark-open | CASE_02 | +7.4 | 9m15 | 236 KB / 92 |
| glm-5.3-flash | CASE_02 | +5.4 | 14m04 | 267 KB / 84 |
| inkling-2-small | CASE_02 | +2.6 | 3m11 | 170 KB / 80 |
| minimax-m3.1-flash | CASE_02 | +5.0 | 50m53 | 1,575 KB / 120 |
| minimax-m3.1-flash | CASE_01 | +4.3 | 51m20 | 1,696 KB / 96 |

Follow-up single run: muse-spark-open CASE_03 R02 cost +6.9 session / +1.2
weekly in 5m16s (221 KB / 88 entries). The same model/case at R01 measured
+13.3 in an earlier campaign — run-to-run variance is large, so bracket every
run instead of reusing a model's old figure.

## Mixed-slot batch (packaging-hardened)

| Model | Case | Δ session | Wall clock | Artifact |
|---|---|---|---|---|
| nemotron-3-ultra | CASE_03 R01 | +5.8 | 23m56 | 159 KB / 81 |
| minimax-m3.1-flash | CASE_03 R02 | +4.1 | 40m19 | 2,862 KB / 86 |
| minimax-m3 | CASE_02 R02 | +7.9 | 14m12 | 810 KB / 87 |
| minimax-m3 | CASE_03 R01 | +9.9 | 46m38 | 724 KB / 81 |

The two MiniMax runs included `session_exports/` (MD + JSONL + manifest); the
nemotron ZIP did not, despite the same explicit export instruction — verify the
entry list per run.

## Rules of thumb

- Spread between cheapest and dearest model is ~39x on identical work.
- CASE_03 costs ~1.6x CASE_02 for the same model (kimi: 23.5 -> 38.7).
- Artifact size does not predict cost: the 811 KB run was nearly free, the
  190 KB run was the most expensive; minimax emits 1.5 MB for ~5 points.
- A `flash` suffix is not a price signal; glm-5.3 cost 4.6x glm-5.3-flash.
- Heavy models need ~25-40 points of headroom. At 90%+ the API refuses calls
  before the run finishes, so the window must be nearly empty before starting
  kimi or glm-5.3.
- Gate at the operator's stated threshold when one is given (90% in the Nov
  2026 R02 campaign); implement it inside the runner as a 5-minute re-read loop
  that logs every reading, not as an agent-side sleep.

## Ollama Cloud model slugs (verified from RESULTS ZIP names)

| Marketing label | Exact slug |
|---|---|
| MiMo V2.6 Flash | mimo-v2.6-flash |
| MiMo V2.6 Pro | mimo-v2.6-pro |
| Muse Spark Open | muse-spark-open |
| GLM 5.3 / 5.3 Flash | glm-5.3 / glm-5.3-flash |
| Inkling 2 Small | inkling-2-small |
| MiniMax M3 / M3.1 Flash | minimax-m3 / minimax-m3.1-flash |
| DeepSeek V4.1 Flash | deepseek-v4.1-flash (`:1017` lands as `deepseek-v4.1-flash-1017`) |
| Kimi K3.1 Pro | kimi-k3.1-pro |
| Mistral Large 4 | mistral-large-4 |
| Nemotron 3 Ultra | nemotron-3-ultra |

Pass the exact slug to `-m` and build the RESULTS glob from it. A repeat
campaign uses the next repeat label (`R02`) so the earlier ZIP is preserved.

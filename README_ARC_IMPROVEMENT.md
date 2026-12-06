# Evaluating and Improving ARC Agent

This repository is a modified copy of the Agentic Requirement Compiler (ARC) used for the SJTU CoPhi research assessment. The original README.md is kept for installation details. This file describes what was added or changed.

No API key or credential is stored in this repository. Keys are read from a local `.env` file (git ignored) or typed on the ARC-Bench website.

## 1. Base versions

| Item | Version |
|---|---|
| Original ARC | https://github.com/code-philia/agentic-requirement-compiler, commit `efe522ba077907704a24e9c7f338ef3d7f96920c` |
| Template submodule | https://github.com/Weiyu-Kong/arc-template.git, commit `2cb94a4ee7dde5b1e8ae7eadd96ed5e27f334554` |
| Benchmark | https://github.com/code-philia/arc-bench-lite, commit `0413e345a46e9d7478350f8788936b65f4f6e5d4` (single commit on main, "build lite bench") |
| Own base change | `b4d7ca50d6667ee637bf193227d31efa181c88b1`: sends the header `x-onr-provider` (OPENAI_PROVIDER) so the DeepSeek gateway accepts the request |

Baseline = original ARC plus the provider header change, with all four improvements switched off.
Model is fixed for every experiment: DeepSeek (`deepseek-chat` locally, `deepseek-flash` on the platform, thinking disabled).

## 2. Hypothesis and improvements

Hypothesis: many failures of ARC with a weaker model come from the agent loop (protocol errors, locked files, startup crashes, invented UI names), not from missing model ability. Four opt-in changes address these. Each is off unless its environment variable is `1`, so the original behaviour is preserved.

### 1. Tolerant tool protocol
- Flag: `ARC_TOLERANT_TOOL_PROTOCOL`
- Problem: the model returns tool calls in a format ARC cannot parse (37 recoveries seen in one run).
- Fix: the call is repaired instead of failing.
- Code: `src/agents/model/tool_protocol.py`
- Commit: `95e5f46c6fcd210d9f3d016d35ad8371e0a75e10`

### 2. Owned backend extension
- Flag: `ARC_EXTEND_OWNED_BACKEND`
- Problem: backend files of earlier requirements were locked, so later requirements could not extend them.
- Fix: later requirements may extend files they depend on.
- Code: `src/agents/runtime/ownership.py`
- Commit: `60166cbfe069847a815336fe487c2d753b6a31f5`

### 3. Backend load check
- Flag: `ARC_VERIFY_BACKEND_LOAD`
- Problem: a partial edit left a backend that crashed at start.
- Fix: the build now also checks that the backend loads.
- Code: `src/app_type_handler/backend_load.py`
- Commit: `304db3adc72f9a3db0e62043f757c7b2f4799681`

### 4. Exact control names
- Flag: `ARC_EXACT_NAMES`
- Problem: controls got invented accessible names, tests copied them, and hidden tests failed.
- Fix: the prompts require the exact name quoted in the requirement.
- Code: `src/agents/context/prompts/exact_names.py`
- Commit: `98f56baeec644b60136daf01012b7a787cff8d48`

Unit tests for each change are in `tests/` (`test_tool_protocol.py`, `test_ownership.py`, `test_backend_load.py`, `test_platform_adapter.py`, `test_exact_names.py`). Run one with `python tests/test_exact_names.py` inside the virtual environment.

## 3. Setup

Install ARC as described in the original README.md (Python virtual environment, `.env` created from `.env_example`, submodule checked out with `git submodule update --init`). For the DeepSeek gateway used here the `.env` contains these variable names (values are private):

```
MODEL
ARC_OPENAI_API_MODE
OPENAI_PROVIDER
OPENAI_API_KEY
OPENAI_BASE_URL
```

## 4. Local runs (PowerShell)

Improved:

```
$env:ARC_TOLERANT_TOOL_PROTOCOL="1"; $env:ARC_EXTEND_OWNED_BACKEND="1"; $env:ARC_VERIFY_BACKEND_LOAD="1"
arc compile ..\arc-bench-lite\arc-bench\keep\requirements -o .\workspace\improved3-keep-run1
```

Baseline: the same command without the flag variables (output folder `workspace\baseline-keep-run2`).

Evaluation of a generated app: build the frontend (`npm --prefix <workspace>\frontend run build`), prepare the database (`npm run db:prepare:e2e --prefix <workspace>\backend`), start it (`npm start --prefix <workspace>\backend`) and run the benchmark Playwright tests against it. Benchmark: ARC-Bench Lite, commit `0413e345a46e9d7478350f8788936b65f4f6e5d4`.

## 5. Platform submission (ARC-Bench)

Build the ZIP from the repository root:

```
python scripts/package_submission.py ../arc-submission.zip
```

The ZIP holds `src/` plus `platform_adapter.py`, which runs before ARC starts. It sets the four flags (defaults in the `DEFAULTS` table of `scripts/submission/platform_adapter.py`), the model (`deepseek-flash`, thinking disabled) and the gateway settings. The platform supplies the base URL and API key; nothing is hard coded.

| Submission | Commit | Flags |
|---|---|---|
| v2 | `13675d9aaa6eb9fc6f6806b8555ed398e9d6aca9` | improvements 1 to 3 on |
| v3 | `98f56baeec644b60136daf01012b7a787cff8d48` | all four on |
| baseline | `e0762924751321a628ab8dbe9d63d790d30dc26c` | all four off (branch `baseline-flags-off`) |

The baseline commit has exactly the same code as v3. Only the four default values in `platform_adapter.py` differ.

## 6. Results, cost, time and stability

All run links, scores, pass counts, token counts, cost calculations, timings and the local experiments are in `records/ARC_RECORDS.md`. Cost method: tokens come from the `[ModelUsage]` log lines (cache hits are included in input), priced at the DeepSeek prices shown on the ARC-Bench meter (deepseek-flash: input 1, output 4, cache hit 0.02 CNY per 1M tokens, observed December 2026). The website score uses a cost of 2 times the meter price; the balance is reduced by the meter price.

## 7. Limitations

Every experiment is a single run, so run to run variation is unknown and no result here is statistically conclusive. Local runs used `deepseek-chat` and a different test set (ARC-Bench Lite) than the platform runs. ARC edits its own tests during repair, so its internal verification can pass while hidden tests fail. Platform runs cover only a few tasks of each competition; unrun tasks count as zero in the overall score.

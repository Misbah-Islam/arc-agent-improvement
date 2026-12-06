# Experiment Records

No API key or credential is stored here. Site times are UTC+8. Model for every experiment: DeepSeek (`deepseek-chat` locally, `deepseek-flash` on the platform, thinking disabled).

## 1. Versions

| Name | Commit | Notes |
|---|---|---|
| Benchmark (bench-lite) | `0413e345a46e9d7478350f8788936b65f4f6e5d4` | https://github.com/code-philia/arc-bench-lite, single commit on main |
| Original ARC | `efe522ba077907704a24e9c7f338ef3d7f96920c` | upstream main |
| Own base | `b4d7ca50d6667ee637bf193227d31efa181c88b1` | provider header for the DeepSeek gateway |
| Improvement 1 | `95e5f46c6fcd210d9f3d016d35ad8371e0a75e10` | tolerant tool protocol, flag `ARC_TOLERANT_TOOL_PROTOCOL` |
| Improvement 2 | `60166cbfe069847a815336fe487c2d753b6a31f5` | owned backend extension, flag `ARC_EXTEND_OWNED_BACKEND` |
| Improvement 3 | `304db3adc72f9a3db0e62043f757c7b2f4799681` | backend load check, flag `ARC_VERIFY_BACKEND_LOAD` |
| Packaging | `15e467d21ec92a63dd4940fd3488519cfa8bf2ad` | platform adapter and ZIP script |
| Model fix | `a98c4c0cc81b0481593c753fb647125585086199` | deepseek-v4-flash, failed with 403 (smoke v1) |
| v2 | `13675d9aaa6eb9fc6f6806b8555ed398e9d6aca9` | deepseek-flash, improvements 1 to 3 on |
| v3 | `98f56baeec644b60136daf01012b7a787cff8d48` | adds Improvement 4, flag `ARC_EXACT_NAMES` |
| Baseline | `e0762924751321a628ab8dbe9d63d790d30dc26c` | same code as v3, all four flags 0 (branch `baseline-flags-off`) |

Template submodule: `src/arc-template` at `2cb94a4ee7dde5b1e8ae7eadd96ed5e27f334554`.

## 2. Platform results (ARC-Bench)

Web Application, same tests for both versions:

| Task | Baseline | v3 | Baseline run | v3 run |
|---|---|---|---|---|
| Personal Notes (keep) | 1 / 33, 114m26s | 19 / 33, 21m28s | [26435e4976f5](https://arc-bench.com/runs/26435e4976f5) | [1051b4f6923d](https://arc-bench.com/runs/1051b4f6923d) |
| BookStack | 3 / 35, 206m36s | 17 / 35, 148m57s | [ca20dbd2288c](https://arc-bench.com/runs/ca20dbd2288c) | [98688b12000f](https://arc-bench.com/runs/98688b12000f) |

| Web Application overall | Baseline (`arc-web-baseline`) | v3 (`arc-web-v3`, leaderboard submission) |
|---|---|---|
| Passed / total | 4 / 715 (0.6%) | 36 / 715 (5.0%) |
| Score | 0.30 | 4.29 |
| Time, summed over the 2 runs | 321m02s | 170m25s |
| Tokens | 19.637M | 16.130M |
| Cost, website rate | 37.8059 CNY | 32.2175 CNY |

Leaderboard (ARC-Bench practice, per task, v3): Personal Notes score 51.71, rank 49, 57.6%, cost 13.0101; BookStack score 39.46, rank 62, 48.6%, cost 19.2074. Overall scores are low because 6 of 8 tasks were not run and count as zero.

ARC-Bench Beta (different, revised tests; not comparable with Web):

| Submission | Task | Result | Time | Run |
|---|---|---|---|---|
| `arc-improved-v2` (leaderboard submission) | keep | 12 / 33 panel (details 12 / 41), competition score 1.89 (12 / 560, rank 13) | 75m36s | [71809181aa78](https://arc-bench.com/runs/71809181aa78) |
| `arc-v3-beta` | keep | 7 / 33, competition score 0.97 | 21m08s | [6b00ecb795fd](https://arc-bench.com/runs/6b00ecb795fd) |

Smoke competition: `arc-improved-v1` failed with 403 (model not in allowed list, configuration error). `arc-improved-v2` passed 5 / 5, score 101.60, rank 34, 22m32s, run [c2b0464dac16](https://arc-bench.com/runs/c2b0464dac16).

## 3. Cost method

- Tokens come from the platform and the `[ModelUsage]` log lines. Cached tokens are included in the input total, so they are not counted twice.
- Meter prices (deepseek-flash, observed 5 to 6 December 2026): input 1, output 4, cache hit 0.02 CNY per 1M tokens. Source: ARC-Bench usage meter.
- Cost = (uncached input x 1 + cache hit x 0.02 + output x 4) / 1M.
- The website shows exactly 2 times the meter price (verified twice). The balance is reduced by the meter price. Real spend is therefore about half the website figure.
- Score: p = 100 K / N, E = 0.4 CNY x K, r = C / E, S = p x r^-0.1 if r <= 1 else p x r^-0.2 (K passed tests, C website cost).
- Example, Web smoke v2: website cost 1.7065, meter cost 0.853 CNY, input 707,797 (cache 82,304), output 56,527.
- Balance log (CNY): 300, 299.146724, 294.590726, 283.166225, 254.659465.
- Check: the last three runs lowered the balance by 28.50676, and half of their website costs (19.2074 + 37.8059) is 28.50665, so real spend is half the website cost. Total spent: 45.34 CNY.
- The Beta v3 cost was not recorded separately (about 4.9 CNY real, derived from the balance).
- Local costs are assumed from the listed prices; local `deepseek-chat` calls were not deducted by the meter.

## 4. Local experiments (`deepseek-chat`, ARC-Bench Lite)

Keep (14 tests):

| Run | Nodes | Tests | Time | Calls | Input / output / cache tokens | Cost CNY |
|---|---|---|---|---|---|---|
| baseline, first (confounded) | 2/7 | 0/14 | 58m49s | 110 | 1,481,888 / 116,484 / 308,608 | 1.65 |
| baseline, flags off | 3/7 | 1/14 | 13m22s | 91 | 1,175,745 / 100,395 / 312,576 | 1.27 |
| improvement 1 | 5/7 | 2/14 | 22m53s | 95 | 1,852,065 / 105,669 / 384,768 | 1.90 |
| improvements 1 and 2 | 7/7 | 0/14 (server crash) | 15m35s | 76 | 1,438,813 / 89,727 / 322,816 | 1.48 |
| improvements 1 to 3 | 7/7 | 11/14 | 17m00s | 79 | 1,453,518 / 90,414 / 362,368 | 1.46 |

BookStack (19 tests): baseline 8/14 nodes, 9/19, 33m50s, 4,530,481 / 210,346 / 668,160 tokens, about 4.72 CNY. Improved 12/14 nodes, 7/19, 36m53s, 5,094,379 / 148,383 / 732,544 tokens, about 4.97 CNY. The improvement did not generalize to BookStack locally.

## 5. Failure analysis (short)

- Protocol errors: the model returned tool calls in a format ARC could not parse (37 recoveries in one run). Fixed by Improvement 1.
- Locked files: backend files owned by earlier requirements could not be extended later. Improvement 2.
- Startup crash: a partial edit left a backend that did not load. Improvement 3.
- Invented names: controls got names such as "Archive note X", tests copied them, hidden tests failed (Beta Keep v2: 21 of 33 failed, 8 of them on a disabled "Change labels" control). Improvement 4.
- Weak verification: ARC edits its own tests, so its internal check can pass while hidden tests fail.

## 6. Limits

Every task has one run per version, so run to run variation is unknown. Beta and Web use different tests. Local runs use a different model name and test set than the platform. Six of the eight Web tasks and five of the six Beta tasks were not run.

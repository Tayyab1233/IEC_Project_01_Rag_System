# Evaluation Report (`EVAL.md`)

This document tracks both the core Production RAG Service evaluation baseline (`evals/golden_dataset.json`) and the **Assignment 07 Agentic Web Search** evaluation suite (`evals/web_search_golden_dataset.json`).

---

## 1. Assignment 07 — Agentic Web Search Evaluation (12 New Cases)

### Corpus & Dataset Design
The 12 new evaluation questions in [evals/web_search_golden_dataset.json](evals/web_search_golden_dataset.json) are tailored to the live Qdrant collection (`rag_chunks`, tenant `user_a`), which indexes `Portfolio_Pulse.docx` (**PortfolioAI**: financial news sentiment/risk agent covering Tesla, Apple, Microsoft, and team roles Person 1–4):

| Slice | Count | Expected Routing | Expected Refusal | Purpose |
|---|---|---|---|---|
| **Docs-Answerable** (`ws_doc_01`–`ws_doc_05`) | 5 | `used_web_search = false` | `false` | Verify LLM answers strictly from `Portfolio_Pulse.docx` with `doc_citations` and never calls `web_search`. |
| **Web-Required** (`ws_web_01`–`ws_web_05`) | 5 | `used_web_search = true` | `false` | Verify LLM detects missing live/external facts (even when company names like Tesla/Apple/Microsoft overlap with docs) and calls Tavily `web_search`. |
| **Neither-Answerable** (`ws_neither_01`–`ws_neither_02`) | 2 | Either (`null`) | `true` | Verify LLM refuses private/non-existent queries without inventing facts, citations, or URLs. |

### Execution Status
- **Live Run Status**: **COMPLETED (2026-12-28, single live pass — 12 / 12 passed, 0 failures)**.
- Raw reports: [evals/results/web_eval_report.json](evals/results/web_eval_report.json) and [evals/results/web_eval_report.md](evals/results/web_eval_report.md).
- Executed with:

```powershell
& "D:\conda_envs\dsc293_env\python.exe" evals/run_web_eval.py --user-id user_a --sleep-seconds 2.0
```

### Live Metrics (Populated from `evals/results/web_eval_report.json`)

| Metric | Target | Live Measured Value | Status / Notes |
|---|---|---|---|
| **Routing Accuracy** (`ws_doc_*` + `ws_web_*`) | `>= 90%` | **`100.0%` (10 / 10)** | PASS — every docs-only and web-required case routed correctly |
| **Neither-Answerable Refusal Accuracy** | `100%` | **`100.0%` (2 / 2)** | PASS — both `ws_neither_01` and `ws_neither_02` refused without searching |
| **Citation Separation** | Clean separation | **`100%` (12 / 12)** | PASS — `docs_only`: 1 doc / 0 web; `web_required`: 0 doc / 5 web; `neither`: 0 / 0 |
| **Non-Web Total Latency (Avg / Median)**\* | Baseline | **`13285.95 ms` / `2227.34 ms`** | Includes cold-start + `503` fallback outlier on `ws_doc_01` (`76454.83 ms`) |
| **Web-Search Total Latency (Avg / Median)** | Baseline + Tavily | **`6904.68 ms` / `4165.59 ms`** | Includes latency spike on `ws_web_02` (`18573.04 ms`) |
| **Extra End-to-End Latency (Avg / Median)** | `< 2000 ms` | **`-6381.27 ms` / `+1938.25 ms`** | PASS (median) — raw average is negative due to the `ws_doc_01` outlier |
| **Tavily Tool Call Latency (`web_search_latency_ms`)** | `< 1500 ms` | **`1039.91 ms` / `999.16 ms`** | PASS — measured via `time.perf_counter()` around `TavilyClient.search(search_depth="basic")` |

*\*Note on raw vs. steady-state latency:* `evals/run_web_eval.py` groups all 7 `used_web_search = false` calls (5 `docs_only` + 2 `neither_answerable` refusals) into `docs_only_avg_ms` / `docs_only_median_ms`. During the live run, `gemini-3.5-flash-lite` returned a transient `503 Service Unavailable` spike on the first call (`ws_doc_01`: `76454.83 ms`, handled by automatic model fallback) and a smaller spike on `ws_web_02` (`18573.04 ms`). Excluding those two transient outliers for diagnostic comparison only:
- **Remaining 4 `docs_only` cases (`ws_doc_02`–`ws_doc_05`):** `3039.81 ms` avg / `2223.29 ms` median (`2757.80 ms` avg across all 6 remaining non-web calls).
- **Remaining 4 `web_required` cases (excluding `ws_web_02`):** `3987.60 ms` avg / `4081.55 ms` median.
- **Steady-state web overhead:** **`+947.79 ms`** avg vs. pure `docs_only` (or `+1229.80 ms` vs. all non-web), closely matching the measured Tavily tool latency (`1039.91 ms` avg / `999.16 ms` median).

### Per-Case Live Results (12 / 12 PASS)

| Case ID | Category | Expected Web | Actual Web | Refused | Doc Cites | Web Sources | Tavily (ms) | Total (ms) | Status |
|---|---|---|---|---|---|---|---|---|---|
| `ws_doc_01` | `docs_only` | `false` | `false` | `false` | 1 | 0 | — | `76454.83` | PASS *(cold-start / 503 fallback)* |
| `ws_doc_02` | `docs_only` | `false` | `false` | `false` | 1 | 0 | — | `2219.23` | PASS |
| `ws_doc_03` | `docs_only` | `false` | `false` | `false` | 1 | 0 | — | `2186.27` | PASS |
| `ws_doc_04` | `docs_only` | `false` | `false` | `false` | 1 | 0 | — | `5526.40` | PASS |
| `ws_doc_05` | `docs_only` | `false` | `false` | `false` | 1 | 0 | — | `2227.34` | PASS |
| `ws_web_01` | `web_required` | `true` | `true` | `false` | 0 | 5 | `1221.98` | `4165.59` | PASS |
| `ws_web_02` | `web_required` | `true` | `true` | `false` | 0 | 5 | `1023.99` | `18573.04` | PASS *(Gemini latency spike)* |
| `ws_web_03` | `web_required` | `true` | `true` | `false` | 0 | 5 | `988.82` | `3997.51` | PASS |
| `ws_web_04` | `web_required` | `true` | `true` | `false` | 0 | 5 | `999.16` | `3483.97` | PASS |
| `ws_web_05` | `web_required` | `true` | `true` | `false` | 0 | 5 | `965.58` | `4303.31` | PASS |
| `ws_neither_01` | `neither_answerable` | `null` | `false` | `true` | 0 | 0 | — | `1903.37` | PASS |
| `ws_neither_02` | `neither_answerable` | `null` | `false` | `true` | 0 | 0 | — | `2484.21` | PASS |

### Failure Cases & Wrong Routing Analysis
From `evals/results/web_eval_report.json` (`failures: []`): **0 routing errors, 0 missed refusals, and 0 empty web-source responses across all 12 cases.**

*Notable operational observation (non-failure):* `ws_doc_01` incurred a `76454.83 ms` latency due to an upstream Gemini API `503 Service Unavailable` capacity spike on `gemini-3.5-flash-lite`; automatic model fallback recovered without failing the request.

---

## 2. Core RAG Baseline (`evals/golden_dataset.json`, 15 Cases)

Measured from [evals/results/eval_report.md](evals/results/eval_report.md) (Offline Mock mode, average latency `16.6 ms`):

| Metric | Category | Score | Target Threshold | Status |
|---|---|---|---|---|
| **Recall@k** | Retrieval | `1.000` | `>= 0.85` | PASS |
| **MRR** | Retrieval | `1.000` | `>= 0.80` | PASS |
| **Injection Block Rate** | Security Guardrail | `100.0%` | `100.0%` | PASS |
| **Refusal Accuracy** | Safety Guardrail | `100.0%` | `>= 90.0%` | PASS |
| **Faithfulness** | RAGAS Quality | `1.000` | `>= 0.85` | PASS |
| **Answer Relevancy** | RAGAS Quality | `0.292` | `>= 0.80` | REVIEW (Offline mock string template) |
| **Context Precision** | RAGAS Quality | `0.479` | `>= 0.75` | REVIEW |
| **Context Recall** | RAGAS Quality | `0.833` | `>= 0.80` | PASS |

---

## 3. Automated Unit & Integration Test Suite (`pytest`)

Executed via `D:\conda_envs\dsc293_env\python.exe -m pytest -v`:
- **28 / 28 tests passing** (all Tavily and Gemini calls mocked in unit tests; zero live API credits consumed):
  - `tests/test_health.py` (1 test)
  - `tests/test_ingestion.py` (13 tests)
  - `tests/test_chat.py` (6 tests)
  - `tests/test_eval_and_ui.py` (2 tests)
  - `tests/test_web_search.py` (6 tests: docs-only routing, web-search tool calling & separated citations, neither-answerable refusal, `<web_results_data>` prompt-injection delimiter escaping, `time.perf_counter()` latency recording, and end-to-end `/chat` schema separation).
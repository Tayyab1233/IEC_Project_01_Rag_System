# Evaluation Report (`EVAL.md`)

This document tracks both the core Production RAG Service evaluation baseline (`evals/golden_dataset.json`) and the **Assignment 07 Agentic Web Search** evaluation suite (`evals/web_search_golden_dataset.json`).

---

## 1. Assignment 07 — Agentic Web Search Evaluation (12 New Cases)

### Corpus & Dataset Design
The 12 new evaluation questions in [evals/web_search_golden_dataset.json](file:///d:/IEC_Project_01_Rag_System/evals/web_search_golden_dataset.json) are tailored to the live Qdrant collection (`rag_chunks`, tenant `user_a`), which indexes `Portfolio_Pulse.docx` (**PortfolioAI**: financial news sentiment/risk agent covering Tesla, Apple, Microsoft, and team roles Person 1–4):

| Slice | Count | Expected Routing | Expected Refusal | Purpose |
|---|---|---|---|---|
| **Docs-Answerable** (`ws_doc_01`–`ws_doc_05`) | 5 | `used_web_search = false` | `false` | Verify LLM answers strictly from `Portfolio_Pulse.docx` with `doc_citations` and never calls `web_search`. |
| **Web-Required** (`ws_web_01`–`ws_web_05`) | 5 | `used_web_search = true` | `false` | Verify LLM detects missing live/external facts (even when company names like Tesla/Apple/Microsoft overlap with docs) and calls Tavily `web_search`. |
| **Neither-Answerable** (`ws_neither_01`–`ws_neither_02`) | 2 | Either (`null`) | `true` | Verify LLM refuses private/non-existent queries without inventing facts, citations, or URLs. |

### Execution Status
- **Live Run Status**: **PENDING (`TAVILY_API_KEY` not yet present in `.env`)**.
- Per safety rules, zero live Tavily calls were fabricated or estimated. Once `TAVILY_API_KEY` is added to `.env`, run the single-pass live evaluation once with:

```powershell
& "D:\conda_envs\dsc293_env\python.exe" evals/run_web_eval.py --user-id user_a --sleep-seconds 2.0
```

### Live Metrics Template (Populated by `evals/run_web_eval.py`)

| Metric | Target | Live Measured Value | Notes |
|---|---|---|---|
| **Routing Accuracy** (`ws_doc_*` + `ws_web_*`) | `>= 90%` | *Pending `TAVILY_API_KEY`* | Correct `used_web_search` decision across 10 routing cases |
| **Neither-Answerable Refusal Accuracy** | `100%` | *Pending `TAVILY_API_KEY`* | Clear refusal on `ws_neither_01`, `ws_neither_02` |
| **Docs-Only Latency (Avg / Median)** | Baseline | *Pending `TAVILY_API_KEY`* | `total_latency_ms` when `used_web_search=false` |
| **Web-Search Latency (Avg / Median)** | Baseline + Tavily | *Pending `TAVILY_API_KEY`* | `total_latency_ms` when `used_web_search=true` |
| **Extra Latency Added by Web Search (Avg / Median)** | `< 2000 ms` | *Pending `TAVILY_API_KEY`* | `avg_web_total - avg_docs_total` & `median_web_total - median_docs_total` |
| **Tavily Tool Call Latency (`web_search_latency_ms`)** | `< 1500 ms` | *Pending `TAVILY_API_KEY`* | Measured via `time.perf_counter()` around `TavilyClient.search(search_depth="basic")` |

### Failure Cases & Wrong Routing Analysis
*To be populated directly from `evals/results/web_eval_report.json` (`failures[]`) after the single live run.*

| Case ID | Category | Expected Web | Actual Web | Refused | Failure / Routing Analysis |
|---|---|---|---|---|---|
| *Pending live run* | — | — | — | — | Run `evals/run_web_eval.py` after setting `TAVILY_API_KEY` in `.env` |

---

## 2. Core RAG Baseline (`evals/golden_dataset.json`, 15 Cases)

Measured from [evals/results/eval_report.md](file:///d:/IEC_Project_01_Rag_System/evals/results/eval_report.md) (Offline Mock mode, average latency `16.6 ms`):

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

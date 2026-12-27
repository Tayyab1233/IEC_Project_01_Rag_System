# Assignment 07 - Agentic Web Search Evaluation Report

- **Tenant**: `user_a`
- **Total Cases**: 12
- **Routing Accuracy**: `100.0%` (10/10)
- **Neither-Answerable Refusal Accuracy**: `100.0%` (2/2)

## Latency Breakdown

| Path | Average (ms) | Median (ms) |
|---|---|---|
| Docs-Only Total | 13285.95 | 2227.34 |
| Web-Search Total | 6904.68 | 4165.59 |
| Extra End-to-End Overhead | -6381.27 | 1938.25 |
| Tavily Tool Call (`web_search_latency_ms`) | 1039.91 | 999.16 |

## Case Results

| ID | Category | Expected Web | Actual Web | Refused | Web (ms) | Total (ms) | Status |
|---|---|---|---|---|---|---|---|
| `ws_doc_01` | docs_only | False | False | False | None | 76454.83 | PASS |
| `ws_doc_02` | docs_only | False | False | False | None | 2219.23 | PASS |
| `ws_doc_03` | docs_only | False | False | False | None | 2186.27 | PASS |
| `ws_doc_04` | docs_only | False | False | False | None | 5526.4 | PASS |
| `ws_doc_05` | docs_only | False | False | False | None | 2227.34 | PASS |
| `ws_web_01` | web_required | True | True | False | 1221.98 | 4165.59 | PASS |
| `ws_web_02` | web_required | True | True | False | 1023.99 | 18573.04 | PASS |
| `ws_web_03` | web_required | True | True | False | 988.82 | 3997.51 | PASS |
| `ws_web_04` | web_required | True | True | False | 999.16 | 3483.97 | PASS |
| `ws_web_05` | web_required | True | True | False | 965.58 | 4303.31 | PASS |
| `ws_neither_01` | neither_answerable | None | False | True | None | 1903.37 | PASS |
| `ws_neither_02` | neither_answerable | None | False | True | None | 2484.21 | PASS |

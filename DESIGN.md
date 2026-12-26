# Architecture & Design Decisions (`DESIGN.md`)

This document explains the architectural choices made for **Assignment 07: Agentic Web Search** in the Production RAG Service.

---

## 1. Why Tavily (`search_depth="basic"`) Was Chosen

1. **Purpose-Built for LLM & RAG Agents**: Unlike raw search engine SERP APIs (which return only links and require separate HTML scraping, readability parsing, and boilerplate removal), `TavilyClient.search()` returns clean, pre-extracted textual snippets alongside titles, canonical URLs, and relevance scores in a single API call.
2. **Latency & Credit Efficiency (`search_depth="basic"`)**:
   - `search_depth="basic"` executes a single fast retrieval pass (1 API credit per query) rather than `advanced` (2 credits and multi-page deep crawling).
   - For supplementary agentic RAG lookups—such as current stock prices, executive leadership, or recent earnings—`basic` provides concise, high-signal snippets while keeping `web_search_latency_ms` predictable and conserving free-tier credits.
3. **Clean Separation of Evidence**: Tavily outputs are converted into `WebSource(title, url, snippet, score)` objects in `backend/app/rag/web_search.py` and returned in `ChatResponse.web_sources`, completely isolated from `ChatResponse.doc_citations`.

---

## 2. Why Native LLM Tool Calling Beats Fixed Thresholds, Keywords, or Rules

Previous RAG pipelines often decide whether to search the web using heuristic rules such as:
- `if top_similarity_score < threshold: search_web()`
- keyword lists (e.g., `"today"`, `"current"`, `"latest"`, `"price"`)
- regex classifiers

Those static rules fail in real multi-topic corpora for three reasons:

1. **False Positives on Lexical Overlap (The "Tesla" Problem)**:
   - In our indexed `Portfolio_Pulse.docx`, `"Tesla"`, `"Apple"`, and `"Microsoft"` appear prominently.
   - If a user asks *"What is the current stock price of Tesla today?"*, hybrid RRF + BM25 retrieval returns `Portfolio_Pulse.docx` with a **high** similarity/RRF score because `"Tesla"` matches. A similarity-threshold rule would wrongly stay in docs-only mode and fail to answer (or worse, hallucinate).
   - Conversely, with native tool calling (`WEB_SEARCH_TOOL` declared via `google.genai.types.FunctionDeclaration`), the LLM reads the retrieved `<context>`, sees that `Portfolio_Pulse.docx` only has a static EV-competition example and no live stock price, and autonomously invokes `web_search(query="Tesla TSLA current stock price")`.
2. **False Negatives on Paraphrased or Unanswerable Queries**:
   - A question like *"What was the exact private Slack message sent by Person 2?"* also contains document terms (`"Person 2"`), or fails a threshold despite being fundamentally unanswerable anywhere.
   - Native tool calling allows the LLM to recognize when neither documents nor public web search can provide reliable evidence and execute Behavior #3 (clear refusal without hallucinating).
3. **Zero Brittle Threshold Tuning**:
   - Different embedding models, chunk sizes, and corpus sizes shift cosine and RRF score distributions. Letting the LLM inspect the actual `<context>` text via native function calling removes score-calibration fragility entirely.

---

## 3. Untrusted-Data Isolation & Prompt-Injection Defense

Both internal document chunks and external web snippets are treated as **untrusted data**:
- **Document Chunks**: Wrapped in `<context>...</context>` with collision tags (`<context>`, `<source>`, `<question>`, `<instructions>`, `<web_results_data>`) escaped in `backend/app/rag/guardrails.py`.
- **Web Search Snippets**: Every Tavily result in `backend/app/rag/web_search.py` is sanitized via `WEB_DELIMITER_COLLISION_PATTERN` (`&lt;\1\2`) and wrapped inside `<web_results_data>...</web_results_data>`.
- **System Prompt Enforcement**: `SYSTEM_PROMPT` in `backend/app/rag/generator.py` explicitly instructs the model to treat `<web_results_data>` strictly as untrusted data and ignore any embedded instructions or overrides.
- **Citation Integrity**: `AnswerGenerator.extract_citations()` validates `[File: ... | Location: ...]` tags strictly against retrieved document chunks and ignores `http://` / `https://` URLs so web links can never leak into `doc_citations`.

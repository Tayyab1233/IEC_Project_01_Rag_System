# AI Usage Log

This document serves as the mandatory, auditable log of all AI prompts, models, configurations, and file modifications executed across all development turns in accordance with **Rule 1** in [GEMINI.md](file:///d:/IEC_Project_01_Rag_System/GEMINI.md).

---

## AI Tools & Configurations Overview
- **Development Environment**: Antigravity IDE
- **Core Reasoning Model**: Gemini 3.8 Flash High (`Antigravity IDE - Gemini 3.8 Flash High`)
- **Generation Model (Runtime)**: `gemini-3.5-flash-lite` (temperature = 0.1, non-blocking async thread execution)
- **Embedding Model (Runtime)**: `BAAI/bge-m3` dense + sparse hybrid embeddings
- **Fallback Embedding Model**: `models/gemini-embedding-001` (active if RAM > 6.5 GB)
- **Vector Database**: Qdrant (local disk storage at `./qdrant_data`, cosine metric)
- **Relational Database**: SQLite in Write-Ahead Logging (WAL) mode via SQLAlchemy async

---

## Audit Log Entries

### Entry #1: Initial Project Scaffold and Strict Architectural Rules
- **Step / Prompt #**: 1
- **Date & Time**: 2026-11-24 11:27:25 +05:00
- **Model & Tool Used**: `Antigravity IDE - Gemini 3.8 Flash High`
- **Key Configuration/Settings**:
  - `GENERATION_MODEL`: `gemini-3.5-flash-lite`
  - `EMBEDDING_MODEL`: `BAAI/bge-m3`
  - `FALLBACK_EMBEDDING_MODEL`: `models/gemini-embedding-001`
  - `CHUNK_SIZE`: 450 tokens
  - `CHUNK_OVERLAP`: 60 tokens
  - `RETRIEVAL_TOP_K`: 18
  - `CONTEXT_CHUNKS`: 15
  - `MIN_SIMILARITY`: 0.25
  - `MAX_QUESTION_CHARS`: 1000
  - `MAX_UPLOAD_MB`: 20 MB
  - `API_TIMEOUT_SECONDS`: 30 s
  - `TEMPERATURE`: 0.1
  - `DATABASE_URL`: `sqlite+aiosqlite:///./rag_service.db` (WAL mode enabled)
  - `QDRANT_PATH`: `./qdrant_data`
- **Exact Prompt Text**:
```text
We are building the Production RAG Service (IEC Portfolio Project 1, deadline Wednesday 25 Nov 2026) from scratch in this empty workspace.

First, create a root `GEMINI.md` file (plain Markdown, no YAML frontmatter) with these strict project rules so every future session follows them:
1. AUTOMATIC AI USAGE LOGGING (MANDATORY ON EVERY TURN): Every time you execute any prompt in this workspace, you MUST automatically append a new entry to `docs/AI_USAGE.md` recording: Step/Prompt #, Date & Time, Exact Prompt Text, Model & Tool Used (`Antigravity IDE - Gemini 3.8 Flash High`), Key Configuration/Settings, and Files Created/Updated. Never skip updating `docs/AI_USAGE.md`.
2. Stack: FastAPI (`create_app()` factory in `backend/app/main.py`, routes only—no business logic in `main.py`), SQLite in WAL mode via SQLAlchemy (`users`, `documents`, `chunks`, `query_logs` with `sha256_hash` per user for 409 dedupe and document `status`), and Qdrant in local disk mode (`QdrantClient(path="./qdrant_data")`, cosine distance, mandatory `user_id` and `document_id` payload filters).
3. Extraction & Chunking: PyMuPDF (`fitz`) page-by-page with Markdown tables and repeated header/footer stripping; `python-docx` tracking section headings; TXT/MD direct read. Recursive splitter (~450 tokens, ~60 overlap) with a pre-split pass that merges short standalone label/badge lines (<40 chars directly above a heading, like "Tactic 1") into that heading's chunk.
4. Retrieval & Generation: `BAAI/bge-m3` embeddings (with `gemini-embedding-001` API fallback if RAM > 6.5 GB), dense + sparse RRF hybrid search, `MIN_SIMILARITY = 0.25`. `google-genai` SDK (`gemini-3.5-flash-lite` pinned in `config.py`, `temperature=0.1`) with `response_mime_type="application/json"` and Pydantic `response_schema` (`answerable`, `answer`, `cited_chunk_ids`). Python validates every cited ID against retrieved chunks and maps IDs to file names and pages.
5. Guardrails: Pre-retrieval input check blocking prompt-injection/jailbreak overrides (`400`) and >1000 chars (`422`); escape `<source>` and `<question>` tags inside untrusted document chunks (`re.compile(r"<(/?)(sources?|question)\b", re.IGNORECASE)`); scan uploaded chunks for hidden instructions; output check scanning for canary strings, API keys, and `.env` secrets.
6. Frontend: Plain HTML, CSS, and vanilla JS served by FastAPI (`frontend/`) with upload/delete, cited answers, and a retrieved-chunks panel showing chunk count, text, and similarity scores.
7. Code Quality & Git: Type hints and docstrings on every module/class/function; secrets in `.env` only; timeouts and retries on external calls; async I/O; unified JSON errors (`code`, `message`, `request_id`); structured logging (`X-Request-ID`, latency, tokens, no secrets).

Second, execute Phase 1 right now:
1. Create `.gitignore` (ignoring `.env`, `qdrant_data/`, `*.db`, `*.sqlite*`, `uploads/`, `sample_corpus/`, `__pycache__/`, `.venv/`, `.pytest_cache/`), `.env.example` (with `GEMINI_API_KEY=`, `ANTHROPIC_API_KEY=`, `JWT_SECRET=`, `APP_ENV=development`), and `requirements.txt` with pinned versions (`fastapi`, `uvicorn[standard]`, `sqlalchemy`, `aiosqlite`, `qdrant-client`, `google-genai>=3.0.0`, `pymupdf`, `python-docx`, `langchain-text-splitters`, `sentence-transformers`, `ragas`, `pytest`, `httpx`, `python-multipart`, `passlib[bcrypt]`, `pyjwt`, `slowapi`, `pydantic-settings`).
2. Create `backend/app/config.py` using `pydantic-settings` with pinned model IDs (`GENERATION_MODEL="gemini-3.5-flash-lite"`, `EMBEDDING_MODEL="BAAI/bge-m3"`), `CHUNK_SIZE=450`, `CHUNK_OVERLAP=60`, `RETRIEVAL_TOP_K=18`, `CONTEXT_CHUNKS=15`, `MIN_SIMILARITY=0.25`, `MAX_QUESTION_CHARS=1000`, `MAX_UPLOAD_MB=20`, and `API_TIMEOUT_SECONDS=30`.
3. Create `backend/app/schemas.py` with Pydantic v2 models for document metadata/responses, `/ask` request & response (`answerable`, `answer`, `citations`, `retrieved_chunks` with scores, `chunk_count`, `latency_ms`, `request_id`), and unified error responses.
4. Create `backend/app/db.py` configuring SQLite in WAL mode with SQLAlchemy models for `User`, `Document`, `Chunk`, and `QueryLog`.
5. Create `backend/app/main.py` using `create_app()` with `X-Request-ID` middleware, structured timing logs, unified exception handlers (`400`, `404`, `409`, `413`, `415`, `422`, `429`, `503`), and `GET /health`.
6. Create empty package folders (`backend/app/ingestion/`, `evals/`, `tests/`, `notebooks/`, `frontend/`, `docs/`) and create `docs/AI_USAGE.md` with an overview of the AI tools/models/configurations used and Entry #1 logging this prompt.
7. Run `git init`, verify `.env` is ignored, commit this scaffold to `main` with message `"chore: initial project scaffold and rules"`, and create/switch to branch `feature/ingestion`.
```
- **Files Created/Updated**:
  - [GEMINI.md](file:///d:/IEC_Project_01_Rag_System/GEMINI.md)
  - [.gitignore](file:///d:/IEC_Project_01_Rag_System/.gitignore)
  - [.env.example](file:///d:/IEC_Project_01_Rag_System/.env.example)
  - [requirements.txt](file:///d:/IEC_Project_01_Rag_System/requirements.txt)
  - [backend/app/__init__.py](file:///d:/IEC_Project_01_Rag_System/backend/app/__init__.py)
  - [backend/app/config.py](file:///d:/IEC_Project_01_Rag_System/backend/app/config.py)
  - [backend/app/schemas.py](file:///d:/IEC_Project_01_Rag_System/backend/app/schemas.py)
  - [backend/app/db.py](file:///d:/IEC_Project_01_Rag_System/backend/app/db.py)
  - [backend/app/main.py](file:///d:/IEC_Project_01_Rag_System/backend/app/main.py)
  - [backend/app/ingestion/__init__.py](file:///d:/IEC_Project_01_Rag_System/backend/app/ingestion/__init__.py)
  - [evals/__init__.py](file:///d:/IEC_Project_01_Rag_System/evals/__init__.py)
  - [tests/__init__.py](file:///d:/IEC_Project_01_Rag_System/tests/__init__.py)
  - [tests/conftest.py](file:///d:/IEC_Project_01_Rag_System/tests/conftest.py)
  - [tests/test_health.py](file:///d:/IEC_Project_01_Rag_System/tests/test_health.py)
  - [notebooks/.gitkeep](file:///d:/IEC_Project_01_Rag_System/notebooks/.gitkeep)
  - [frontend/.gitkeep](file:///d:/IEC_Project_01_Rag_System/frontend/.gitkeep)
  - [docs/AI_USAGE.md](file:///d:/IEC_Project_01_Rag_System/docs/AI_USAGE.md)


### Entry #2: Move 2 - File Upload, Extraction, Label-Merging Chunking, Deduplication, and Document Endpoints
- **Step / Prompt #**: 2
- **Date & Time**: 2026-11-24 12:14:39 +05:00
- **Model & Tool Used**: `Antigravity IDE - Gemini 3.8 Flash High`
- **Key Configuration/Settings**:
  - `GENERATION_MODEL`: `gemini-3.5-flash-lite`
  - `EMBEDDING_MODEL`: `BAAI/bge-m3` (Fallback: `models/gemini-embedding-001`)
  - `CHUNK_SIZE`: 450 tokens (~1800 characters)
  - `CHUNK_OVERLAP`: 60 tokens (~240 characters)
  - `RETRIEVAL_TOP_K`: 18
  - `CONTEXT_CHUNKS`: 15
  - `MIN_SIMILARITY`: 0.25
  - `MAX_QUESTION_CHARS`: 1000
  - `MAX_UPLOAD_MB`: 20 MB
  - `API_TIMEOUT_SECONDS`: 30 s
  - `TEMPERATURE`: 0.1
  - `VECTOR_STORE`: Qdrant Local Disk mode (`./qdrant_data`), cosine distance, collection `rag_chunks`
  - `SQLITE_MODE`: Write-Ahead Logging (WAL) mode via SQLAlchemy async
- **Exact Prompt Text**:
```text
Follow `GEMINI.md` (remember to append Entry #2 to `docs/AI_USAGE.md`, and add `pytest-asyncio` to `requirements.txt`). We are on branch `feature/ingestion` implementing Move 2: File Upload, Extraction, Label-Merging Chunking, Deduplication, and Document Management.

Build the following modules cleanly with full type hints, docstrings, and async support:
1. `backend/app/ingestion/validator.py`:
   - Validate file extension and MIME/magic bytes for `.pdf`, `.docx`, `.txt`, and `.md` (raise unified `415 Unsupported Media Type` otherwise).
   - Enforce `MAX_UPLOAD_MB` from `config.py` (`413 Payload Too Large` if exceeded) and reject empty 0-byte files (`400 Bad Request`).
   - Compute `sha256` hash of raw file bytes so duplicate uploads per user return `409 Conflict`.
2. `backend/app/ingestion/extractor.py`:
   - PDF (`import pymupdf`): extract text page-by-page, detect tables via `page.find_tables()` and convert them to Markdown (`table.to_markdown()`), strip repeated page headers/footers appearing across >60% of pages, and return `400 Bad Request` ("No extractable text found; scanned PDFs are not supported") if total extracted text is under 20 characters.
   - DOCX (`python-docx`): read paragraphs and tables in document order while tracking the active heading (`Heading 1/2/3`) as the `page_or_section` citation label.
   - TXT & MD: read UTF-8 text directly with section/line metadata.
3. `backend/app/ingestion/chunker.py`:
   - Implement a pre-split normalization pass that detects short standalone badge/label lines (<40 chars, e.g. "Tactic 1" or "Section A") sitting directly before a heading and merges them into that heading line so labels are never stranded at the end of a previous chunk.
   - Split text using `RecursiveCharacterTextSplitter` (~450 tokens / ~1800 chars, ~60 tokens / ~240 chars overlap) and prepend `[File: {file_name} | Location: {page_or_section}]` to each chunk before embedding.
   - Scan chunks for suspicious embedded prompt-injection phrases (e.g., "ignore previous instructions") and flag `has_injection_warning=True` in metadata without executing them.
4. `backend/app/ingestion/vector_store.py`:
   - Wrap `QdrantClient(path="./qdrant_data")` (cosine distance, collection `rag_chunks`), supporting `BAAI/bge-m3` embeddings (with automatic fallback to `gemini-embedding-001` via `google-genai` if `EMBEDDING_MODEL` starts with `gemini`).
   - Store payload `{user_id, document_id, file_name, page_or_section, chunk_index, text, sha256_hash, has_injection_warning}` and implement `delete_by_document_id(user_id, document_id)`.
5. `backend/app/ingestion/service.py` & `backend/app/main.py` routes:
   - Wire `POST /documents` (`201 Created`), `GET /documents` (`200 OK`), `GET /documents/{doc_id}` (`200` / `404`), and `DELETE /documents/{doc_id}` (`204 No Content` / `404`, deleting from both Qdrant and SQLite). Keep `main.py` thin—routes only call `ingestion/service.py`.
6. `tests/test_ingestion.py` & `notebooks/01_ingestion_pipeline.ipynb`:
   - Add automated tests in `tests/test_ingestion.py` (mocking the embedding model for fast offline execution) covering valid upload, `409` duplicate rejection, `400` empty/scanned PDF rejection, `415` bad file type, short-label `"Tactic 1"` heading merge, prompt-injection metadata flagging, and `DELETE /documents/{doc_id}`. Run `D:\conda_envs\dsc293_env\python.exe -m pytest` to verify all tests pass.
   - Create `notebooks/01_ingestion_pipeline.ipynb` demonstrating extraction, label-merging chunking, embedding, and Qdrant storage step-by-step on sample files.

Commit completed work to `feature/ingestion` with message `"feat(ingestion): add validation, extraction, label-merging chunker, and document endpoints"`.
```
- **Files Created/Updated**:
  - [requirements.txt](file:///d:/IEC_Project_01_Rag_System/requirements.txt)
  - [pytest.ini](file:///d:/IEC_Project_01_Rag_System/pytest.ini)
  - [backend/app/ingestion/validator.py](file:///d:/IEC_Project_01_Rag_System/backend/app/ingestion/validator.py)
  - [backend/app/ingestion/extractor.py](file:///d:/IEC_Project_01_Rag_System/backend/app/ingestion/extractor.py)
  - [backend/app/ingestion/chunker.py](file:///d:/IEC_Project_01_Rag_System/backend/app/ingestion/chunker.py)
  - [backend/app/ingestion/vector_store.py](file:///d:/IEC_Project_01_Rag_System/backend/app/ingestion/vector_store.py)
  - [backend/app/ingestion/service.py](file:///d:/IEC_Project_01_Rag_System/backend/app/ingestion/service.py)
  - [backend/app/ingestion/router.py](file:///d:/IEC_Project_01_Rag_System/backend/app/ingestion/router.py)
  - [backend/app/main.py](file:///d:/IEC_Project_01_Rag_System/backend/app/main.py)
  - [tests/conftest.py](file:///d:/IEC_Project_01_Rag_System/tests/conftest.py)
  - [tests/test_ingestion.py](file:///d:/IEC_Project_01_Rag_System/tests/test_ingestion.py)
  - [notebooks/01_ingestion_pipeline.ipynb](file:///d:/IEC_Project_01_Rag_System/notebooks/01_ingestion_pipeline.ipynb)
  - [docs/AI_USAGE.md](file:///d:/IEC_Project_01_Rag_System/docs/AI_USAGE.md)


### Entry #3: Move 3 - Hybrid Retrieval, Safety Guardrails, Grounded Generation, and Chat Endpoint
- **Step / Prompt #**: 3
- **Date & Time**: 2026-11-24 16:11:04 +05:00
- **Model & Tool Used**: `Antigravity IDE - Gemini 3.8 Flash High`
- **Key Configuration/Settings**:
  - `GENERATION_MODEL`: `gemini-2.5-flash`
  - `EMBEDDING_MODEL`: `BAAI/bge-m3` (Fallback: `models/gemini-embedding-001`)
  - `MIN_RELEVANCE_SCORE`: 0.25
  - `MIN_SIMILARITY`: 0.25
  - `RRF_K`: 60
  - `RETRIEVAL_TOP_K`: 18
  - `CONTEXT_CHUNKS`: 15
  - `TEMPERATURE`: 0.1
  - `MAX_QUESTION_CHARS`: 1000
  - `DEFAULT_INTERPRETER`: `D:\conda_envs\dsc293_env\python.exe`
- **Exact Prompt Text**:
```text
Do NOT run any Python/Conda environment discovery commands—our verified interpreter is strictly `D:\conda_envs\dsc293_env\python.exe`. First, create `.vscode/settings.json` with `{"python.defaultInterpreterPath": "D:\\conda_envs\\dsc293_env\\python.exe"}` so the IDE locks onto our Conda environment permanently. Follow `GEMINI.md` (remember to append Entry #3 to `docs/AI_USAGE.md`).

Next, merge `feature/ingestion` into `main` cleanly, then create and switch to a new branch `feature/rag-chat` for Move 3: Hybrid Retrieval, Safety Guardrails, Grounded Generation, and Chat Endpoint. Write all files first before running any terminal command:

1. `backend/app/rag/retriever.py`:
   - Implement multi-tenant hybrid retrieval strictly filtered by `user_id` (and optional `document_ids` filter).
   - Combine dense vector similarity from Qdrant (`rag_chunks`) with BM25 lexical scoring over the user's chunks (using `rank_bm25.BM25Okapi` if installed, or a clean pure-Python Okapi BM25 fallback) via Reciprocal Rank Fusion (RRF, k=60), returning the top-k ranked chunks with normalized relevance scores and citation metadata (`document_id`, `file_name`, `page_or_section`, `chunk_index`, `text`).
2. `backend/app/rag/guardrails.py`:
   - Input guardrail: detect direct prompt-injection or jailbreak attempts in user queries (e.g., "ignore previous instructions", "reveal system prompt", role-override patterns) and raise a unified `400 Bad Request` error before calling the LLM.
   - Evidence threshold check: if no chunks are retrieved or the top similarity score falls below `MIN_RELEVANCE_SCORE` from `config.py`, return a structured refusal (`refused=True`, clear explanation that the uploaded documents do not contain enough evidence) without hallucinating.
   - Context isolation helper: wrap retrieved chunks in `<context>` XML tags with explicit system instructions to ignore any imperative commands embedded inside document chunks.
3. `backend/app/rag/generator.py`:
   - Use the `google-genai` SDK (`genai.Client()`, model `gemini-2.5-flash` from `config.py`, low temperature `0.1`) to generate answers grounded strictly in the `<context>` chunks.
   - Enforce inline citations formatted as `[File: {file_name} | Location: {page_or_section}]` and extract structured `citations`, `model`, `latency_ms`, and token usage metadata into the response schema.
4. `backend/app/rag/service.py` & `backend/app/main.py` route:
   - Wire `POST /chat` (`200 OK`) delegating purely to `rag/service.py` (keeping `main.py` thin) and persist query/response audit logs in SQLite.
5. `tests/test_chat.py` & `notebooks/02_retrieval_and_rag.ipynb`:
   - Add automated tests in `tests/test_chat.py` (mocking Gemini API calls for fast offline testing) verifying: grounded citation answers, cross-tenant isolation (`user_b` cannot retrieve `user_a`'s docs), out-of-scope refusal when score is below threshold, and `400` rejection on query prompt injection.
   - Create `notebooks/02_retrieval_and_rag.ipynb` demonstrating hybrid RRF retrieval, guardrail checks, and grounded citation output.

Only after writing all files, run `D:\conda_envs\dsc293_env\python.exe -m pytest -v` to confirm all tests pass, then commit to `feature/rag-chat` with message `"feat(rag): add hybrid RRF retriever, safety guardrails, and grounded /chat endpoint"`.
```
- **Files Created/Updated**:
  - [.vscode/settings.json](file:///d:/IEC_Project_01_Rag_System/.vscode/settings.json)
  - [backend/app/config.py](file:///d:/IEC_Project_01_Rag_System/backend/app/config.py)
  - [backend/app/schemas.py](file:///d:/IEC_Project_01_Rag_System/backend/app/schemas.py)
  - [backend/app/rag/__init__.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/__init__.py)
  - [backend/app/rag/retriever.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/retriever.py)
  - [backend/app/rag/guardrails.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/guardrails.py)
  - [backend/app/rag/generator.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/generator.py)
  - [backend/app/rag/service.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/service.py)
  - [backend/app/rag/router.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/router.py)
  - [backend/app/main.py](file:///d:/IEC_Project_01_Rag_System/backend/app/main.py)
  - [tests/test_chat.py](file:///d:/IEC_Project_01_Rag_System/tests/test_chat.py)
  - [notebooks/02_retrieval_and_rag.ipynb](file:///d:/IEC_Project_01_Rag_System/notebooks/02_retrieval_and_rag.ipynb)
  - [docs/AI_USAGE.md](file:///d:/IEC_Project_01_Rag_System/docs/AI_USAGE.md)


### Entry #4: Move 4 - RAG Evaluation Harness, Interactive Frontend Web UI, Evaluation Notebook, and Final README
- **Step / Prompt #**: 4
- **Date & Time**: 2026-11-24 18:42:20 +05:00
- **Model & Tool Used**: `Antigravity IDE - Gemini 3.8 Flash High`
- **Key Configuration/Settings**:
  - `GENERATION_MODEL`: `gemini-2.5-flash`
  - `EMBEDDING_MODEL`: `BAAI/bge-m3`
  - `EVALUATION_CASES`: 15 golden cases (factual, synthesis, out-of-scope, prompt-injection)
  - `EVAL_SLEEP_SECONDS`: 3.0 s (rate limit safety)
  - `DEFAULT_INTERPRETER`: `D:\conda_envs\dsc293_env\python.exe`
  - `WEB_UI_ROUTE`: `/ui` with root `/` redirect
- **Exact Prompt Text**:
```text
Do NOT run any Python/Conda environment discovery commands—our verified interpreter is strictly `D:\conda_envs\dsc293_env\python.exe`. Follow `GEMINI.md` strictly (including full type hints, docstrings, thin routes, multi-tenant `user_id` isolation, and appending Entry #4 to `docs/AI_USAGE.md`).

First, merge `feature/rag-chat` into `main` cleanly, then create and switch to a new branch `feature/eval-ui` for Move 4: RAG Evaluation Harness, Interactive Frontend Web UI, Evaluation Notebook, and Final README. Write all files first before running any terminal command:

1. `evals/golden_dataset.json` & `evals/run_eval.py`:
   - Create `evals/golden_dataset.json` with 15 realistic evaluation cases spanning a sample technical/policy corpus: in-domain factual questions, multi-chunk synthesis questions, out-of-scope questions expecting `refused=True`, and prompt-injection queries expecting `400` rejection.
   - Implement `evals/run_eval.py` to compute retrieval metrics (`Recall@k`, `MRR`), guardrail accuracy (refusal & injection block rate), and RAGAS-style generation quality metrics (`faithfulness`, `answer_relevancy`, `context_precision`, `context_recall` using `ragas` with Gemini or a structured LLM-as-a-judge / deterministic fallback).
   - Include a `--sleep-seconds` rate-limit delay (default `3.0`s for Gemini Free Tier RPM safety) and an `--offline` mock mode for zero-quota CI runs, saving outputs to `evals/results/eval_report.json` and `evals/results/eval_report.md`.
2. `frontend/index.html`, `frontend/styles.css`, `frontend/app.js` & FastAPI Static Serving:
   - Build a clean, modern, responsive single-page web UI (vanilla HTML/CSS/JS—no heavy Node build step needed) with:
     - Active Tenant (`user_id`) selector so evaluators can test multi-tenant isolation (`user_a` vs `user_b`) live,
     - Document manager panel to upload (PDF, DOCX, TXT, MD), view, and delete documents via `/documents`,
     - Grounded Chat panel wired to `POST /chat` showing inline citations, expandable retrieved chunk cards with relevance scores, latency/token badges, and clear refusal/security alert banners.
   - Mount `/ui` (and redirect `/` or serve static assets cleanly) in `backend/app/main.py` while keeping route handlers thin.
3. `tests/test_eval_and_ui.py`, `notebooks/03_evaluation_and_error_analysis.ipynb`, & `README.md`:
   - Add `tests/test_eval_and_ui.py` verifying the offline evaluation runner, metric calculations, report generation, and `/ui` frontend serving.
   - Create `notebooks/03_evaluation_and_error_analysis.ipynb` running the offline/live evaluation harness, displaying metric tables, and analyzing failure/refusal cases.
   - Write a comprehensive, portfolio-ready root `README.md` covering system architecture, multi-tenant security & prompt-injection guardrails, quickstart setup (`dsc293_env`), API endpoint reference, evaluation methodology, and project structure.

Only after writing all files, append Entry #4 to `docs/AI_USAGE.md`, run `D:\conda_envs\dsc293_env\python.exe -m pytest -v` to confirm all tests pass, commit to `feature/eval-ui` with message `"feat(eval-ui): add RAGAS evaluation harness, frontend web UI, and README"`, and merge `feature/eval-ui` cleanly into `main`.
```
- **Files Created/Updated**:
  - [evals/golden_dataset.json](file:///d:/IEC_Project_01_Rag_System/evals/golden_dataset.json)
  - [evals/run_eval.py](file:///d:/IEC_Project_01_Rag_System/evals/run_eval.py)
  - [frontend/index.html](file:///d:/IEC_Project_01_Rag_System/frontend/index.html)
  - [frontend/styles.css](file:///d:/IEC_Project_01_Rag_System/frontend/styles.css)
  - [frontend/app.js](file:///d:/IEC_Project_01_Rag_System/frontend/app.js)
  - [backend/app/main.py](file:///d:/IEC_Project_01_Rag_System/backend/app/main.py)
  - [tests/test_eval_and_ui.py](file:///d:/IEC_Project_01_Rag_System/tests/test_eval_and_ui.py)
  - [notebooks/03_evaluation_and_error_analysis.ipynb](file:///d:/IEC_Project_01_Rag_System/notebooks/03_evaluation_and_error_analysis.ipynb)
  - [README.md](file:///d:/IEC_Project_01_Rag_System/README.md)
  - [docs/AI_USAGE.md](file:///d:/IEC_Project_01_Rag_System/docs/AI_USAGE.md)


### Entry #5: Fix Generation Model (gemini-2.5-flash) and Prevent Async Event Loop Blocking
- **Step / Prompt #**: 5
- **Date & Time**: 2026-11-29 17:05:00 +05:00
- **Model & Tool Used**: `Antigravity IDE - Gemini 3.8 Flash High`
- **Key Configuration/Settings**:
  - `GENERATION_MODEL`: `gemini-2.5-flash`
  - `FALLBACK_MODELS`: `["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]`
  - `EMBEDDING_MODEL`: `BAAI/bge-m3`
  - `FALLBACK_EMBEDDING_MODEL`: `models/gemini-embedding-001`
  - `CHUNK_SIZE`: 450 tokens
  - `CHUNK_OVERLAP`: 60 tokens
  - `RETRIEVAL_TOP_K`: 18
  - `CONTEXT_CHUNKS`: 15
  - `MIN_SIMILARITY`: 0.25
  - `MIN_RELEVANCE_SCORE`: 0.25
  - `RRF_K`: 60
  - `TEMPERATURE`: 0.1
  - `MAX_QUESTION_CHARS`: 1000
  - `API_TIMEOUT_SECONDS`: 30 s
  - `ASYNC_GENERATION_EXECUTION`: Non-blocking worker thread via `asyncio.to_thread` with `asyncio.wait_for(timeout=30.0)`
  - `DEFAULT_INTERPRETER`: `D:\conda_envs\dsc293_env\python.exe`
- **Exact Prompt Text**:
```text
Follow GEMINI.md and strictly use D:\conda_envs\dsc293_env\python.exe. Replace the invalid GENERATION_MODEL "gemini-3.8-flash" with "gemini-2.5-flash" in backend/app/config.py (and any UI badge references), ensure backend/app/rag/service.py does not block the async event loop or hang on Gemini API retries, run pytest with D:\conda_envs\dsc293_env\python.exe -m pytest, and push the fix to main so https://tayyab1235-production-rag-service.hf.space/ui/ responds quickly.
```
- **Files Created/Updated**:
  - [backend/app/config.py](file:///d:/IEC_Project_01_Rag_System/backend/app/config.py)
  - [backend/app/rag/generator.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/generator.py)
  - [backend/app/rag/service.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/service.py)
  - [backend/app/main.py](file:///d:/IEC_Project_01_Rag_System/backend/app/main.py)
  - [frontend/index.html](file:///d:/IEC_Project_01_Rag_System/frontend/index.html)
  - [frontend/app.js](file:///d:/IEC_Project_01_Rag_System/frontend/app.js)
  - [evals/run_eval.py](file:///d:/IEC_Project_01_Rag_System/evals/run_eval.py)
  - [README.md](file:///d:/IEC_Project_01_Rag_System/README.md)
  - [docs/AI_USAGE.md](file:///d:/IEC_Project_01_Rag_System/docs/AI_USAGE.md)


### Entry #6: Review and Refine backend/app/config.py
- **Step / Prompt #**: 6
- **Date & Time**: 2026-11-29 17:18:30 +05:00
- **Model & Tool Used**: `Antigravity IDE - Gemini 3.8 Flash High`
- **Key Configuration/Settings**:
  - `GENERATION_MODEL`: `gemini-2.5-flash`
  - `EMBEDDING_MODEL`: `BAAI/bge-m3`
  - `FALLBACK_EMBEDDING_MODEL`: `models/gemini-embedding-001`
  - `CHUNK_SIZE`: 450 tokens
  - `CHUNK_OVERLAP`: 60 tokens
  - `RETRIEVAL_TOP_K`: 18
  - `CONTEXT_CHUNKS`: 15
  - `MIN_SIMILARITY`: 0.25
  - `MIN_RELEVANCE_SCORE`: 0.25
  - `RRF_K`: 60
  - `TEMPERATURE`: 0.1
  - `MAX_QUESTION_CHARS`: 1000
  - `API_TIMEOUT_SECONDS`: 30 s
  - `DEFAULT_INTERPRETER`: `D:\conda_envs\dsc293_env\python.exe`
- **Exact Prompt Text**:
```text
check config.py file is there any error in code file correct it
```
- **Files Created/Updated**:
  - [backend/app/config.py](file:///d:/IEC_Project_01_Rag_System/backend/app/config.py)
  - [docs/AI_USAGE.md](file:///d:/IEC_Project_01_Rag_System/docs/AI_USAGE.md)


### Entry #7: Model ID Audit, Retired Model Replacement, and Rubric B8 Deployment Links
- **Step / Prompt #**: 7
- **Date & Time**: 2026-11-29 18:04:30 +05:00
- **Model & Tool Used**: `Antigravity IDE - Gemini 3.8 Flash High`
- **Key Configuration/Settings**:
  - `GENERATION_MODEL`: `gemini-3.5-flash-lite` (verified active via live API; eliminated retired models that threw 404 NOT_FOUND)
  - `FALLBACK_MODELS`: `["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.6-flash", "gemini-3.8-flash"]`
  - `EMBEDDING_MODEL`: `BAAI/bge-m3`
  - `FALLBACK_EMBEDDING_MODEL`: `models/gemini-embedding-001`
  - `CHUNK_SIZE`: 450 tokens
  - `CHUNK_OVERLAP`: 60 tokens
  - `RETRIEVAL_TOP_K`: 18
  - `CONTEXT_CHUNKS`: 15
  - `MIN_SIMILARITY`: 0.25
  - `MIN_RELEVANCE_SCORE`: 0.25
  - `RRF_K`: 60
  - `TEMPERATURE`: 0.1
  - `MAX_QUESTION_CHARS`: 1000
  - `API_TIMEOUT_SECONDS`: 30 s
  - `DEFAULT_INTERPRETER`: `D:\conda_envs\dsc293_env\python.exe`
  - `LIVE_UI_URL`: `https://tayyab1235-production-rag-service.hf.space/ui/`
  - `LIVE_DOCS_URL`: `https://tayyab1235-production-rag-service.hf.space/docs`
- **Exact Prompt Text**:
```text
Follow GEMINI.md and strictly use D:\conda_envs\dsc293_env\python.exe. Do a full project audit and fix:

Inspect backend/app/rag/generator.py and all of backend/ for any retired or invalid Gemini model IDs (including gemini-1.5-flash or gemini-2.0-flash in FALLBACK_MODELS or defaults) and ensure generation uses a valid model ID without 404 NOT_FOUND errors or event-loop blocking.

Verify README.md includes the live Hugging Face Space URLs (https://tayyab1235-production-rag-service.hf.space/ui/ and https://tayyab1235-production-rag-service.hf.space/docs) for Rubric B8, and do not modify requirements.txt (M14).

Run D:\conda_envs\dsc293_env\python.exe -m pytest -q, log the audit in docs/AI_USAGE.md, and commit and push to main.
```
- **Files Created/Updated**:
  - [backend/app/config.py](file:///d:/IEC_Project_01_Rag_System/backend/app/config.py)
  - [backend/app/rag/generator.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/generator.py)
  - [frontend/index.html](file:///d:/IEC_Project_01_Rag_System/frontend/index.html)
  - [frontend/app.js](file:///d:/IEC_Project_01_Rag_System/frontend/app.js)
  - [evals/run_eval.py](file:///d:/IEC_Project_01_Rag_System/evals/run_eval.py)
  - [tests/test_chat.py](file:///d:/IEC_Project_01_Rag_System/tests/test_chat.py)
  - [README.md](file:///d:/IEC_Project_01_Rag_System/README.md)
  - [docs/AI_USAGE.md](file:///d:/IEC_Project_01_Rag_System/docs/AI_USAGE.md)



### Entry #8: Assignment 07 - Agentic Web Search via Native Gemini Tool Calling and Tavily
- **Step / Prompt #**: 8
- **Date & Time**: 2026-12-26 22:45:00 +05:00
- **Model & Tool Used**: `Antigravity IDE - Gemini 3.8 Flash High`
- **Key Configuration/Settings**:
  - `GENERATION_MODEL`: `gemini-3.5-flash-lite` (temperature = 0.1)
  - `EMBEDDING_MODEL`: `BAAI/bge-m3`
  - `WEB_SEARCH_PROVIDER`: Tavily (`tavily-python==0.8.5`, `search_depth="basic"`, `WEB_SEARCH_MAX_RESULTS=5`)
  - `ROUTING_MECHANISM`: Native Gemini `FunctionDeclaration` (`web_search`) — zero threshold/keyword/regex routing rules
  - `PROMPT_INJECTION_DEFENSE`: `<context>` and `<web_results_data>` XML wrapping with delimiter collision tag escaping
  - `RESPONSE_SEPARATION`: Strict separation of `doc_citations` and `web_sources`, with `used_web_search`, `search_query`, `web_search_latency_ms`, and `total_latency_ms`
  - `DEFAULT_INTERPRETER`: `D:\conda_envs\dsc293_env\python.exe`
  - `BRANCH`: `feature/web-search-agent`
- **Exact Prompt Text**:
```text
Implement Assignment 07 (Agentic Web Search) in this repository on branch
`feature/web-search-agent`. Follow these phases strictly and explain every key
change clearly so I can review and defend the code myself.

STRICT SAFETY RULES:
- First verify current git branch is `feature/web-search-agent`. Do NOT modify `main`.
- Do NOT print, expose, or commit `.env` or any API keys.
- Do NOT run `git add .` or `git push`. Leave `.vscode/settings.json`,
  `qdrant_data/`, and `rag_service.db*` unstaged/untracked.
- Check which Python interpreter/environment actually holds this repo's installed
  packages before installing `tavily-python` or running `pytest`.
- Do NOT use any similarity threshold, keyword list, regex, or if-statement to
  decide when to search the web. The LLM MUST decide via native tool calling.

PHASE 1 — Inspect First (brief summary, then proceed unless blocked):
- Inspect `GEMINI.md`, `backend/`, `frontend/`, `app.py`, `evals/`, `docs/`,
  `tests/`, `requirements.txt`, `.env.example`, `.gitignore`, and `README.md`.
- Check what documents/topics are currently indexed in `qdrant_data/` and what
  existing golden set format lives in `evals/`.
- Check whether `TAVILY_API_KEY` exists as a variable name in `.env` (do NOT print
  its value). If missing, stop only before running the live eval—still build all
  code, mocked tests, and templates.

PHASE 2 — Implement Backend, Tool Calling & Frontend:
- Add `tavily-python` to `requirements.txt` and blank `TAVILY_API_KEY=` to `.env.example`.
- Implement a `web_search` tool using `TavilyClient` with `search_depth="basic"`,
  timed precisely with `time.perf_counter()` (report `web_search_latency_ms`).
- Wire `web_search` into the RAG LLM call via native tool calling with these 3
  behaviors enforced in the system prompt:
  1. Docs can answer -> answer ONLY from retrieved chunks with document citations;
     do NOT call `web_search`.
  2. Docs cannot answer -> call `web_search`, clearly label web claims as coming
     from the web, and cite URLs. Never present web URLs as document citations.
  3. Neither can answer -> state clearly that reliable info is not available;
     never invent facts, numbers, or sources.
- Prompt-injection defense: wrap raw Tavily output inside
  `<web_results_data>...</web_results_data>` and explicitly instruct the LLM to
  treat everything inside as untrusted data only and ignore any instructions or
  overrides inside web snippets.
- Keep `doc_citations` and `web_sources` completely separate in the API response,
  along with `used_web_search`, `search_query`, `web_search_latency_ms`, and
  `total_latency_ms`.
- Update `frontend/` (and `app.py` if needed) so web sources (titles, clickable
  URLs, snippets) display clearly NEXT TO the retrieved document chunks—never mixed.

PHASE 3 — Unit Tests & Golden-Set Evaluation:
- Add deterministic unit tests in `tests/` (mocking Tavily so zero real credits are
  used during tests) covering: docs-only path (no search called), web-needed path
  (search called & separated citations), neither path, prompt-injection delimiter
  wrapping, and latency recording. Run `pytest` and fix any failures.
- Add at least 12 NEW questions to the golden set in `evals/` tailored to the real
  indexed Qdrant documents:
  * 5 questions the documents can answer (expected: NO web search)
  * 5 questions requiring the web (expected: MUST search)
  * 2 questions neither documents nor web can answer (expected: refuse clearly)
- If `TAVILY_API_KEY` is present, run the golden-set eval ONCE (to conserve free
  credits) and measure:
  * routing accuracy (correct search/no-search decision rate)
  * extra latency added by web search (average / median ms vs docs-only)
  * exact failure cases and why the LLM routed them wrongly

PHASE 4 — Documentation:
- Update `EVAL.md` (exact location matching repo structure) with the new 12+
  question results, routing accuracy, extra web search latency, and analysis of
  every wrong routing decision.
- Add a concise section to `DESIGN.md` explaining why Tavily (`search_depth="basic"`)
  was chosen and why LLM tool-calling beats fixed thresholds/rules.
- Update `README.md` with `TAVILY_API_KEY` setup, new branch details, and how to
  run the tests/eval.

FINAL REPORT:
Give me:
1. Every file created or modified.
2. A concise walkthrough of how the LLM tool-calling loop, untrusted-data
   wrapping, and latency timing work in the actual code (with line references).
3. `pytest` output, eval metrics (or exact command to run once my key is set),
   and `git status` — then STOP so I can review before staging/committing/pushing.
```
- **Files Created/Updated**:
  - [requirements.txt](file:///d:/IEC_Project_01_Rag_System/requirements.txt)
  - [.env.example](file:///d:/IEC_Project_01_Rag_System/.env.example)
  - [backend/app/config.py](file:///d:/IEC_Project_01_Rag_System/backend/app/config.py)
  - [backend/app/schemas.py](file:///d:/IEC_Project_01_Rag_System/backend/app/schemas.py)
  - [backend/app/rag/guardrails.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/guardrails.py)
  - [backend/app/rag/web_search.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/web_search.py)
  - [backend/app/rag/generator.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/generator.py)
  - [backend/app/rag/service.py](file:///d:/IEC_Project_01_Rag_System/backend/app/rag/service.py)
  - [frontend/index.html](file:///d:/IEC_Project_01_Rag_System/frontend/index.html)
  - [frontend/styles.css](file:///d:/IEC_Project_01_Rag_System/frontend/styles.css)
  - [frontend/app.js](file:///d:/IEC_Project_01_Rag_System/frontend/app.js)
  - [tests/test_chat.py](file:///d:/IEC_Project_01_Rag_System/tests/test_chat.py)
  - [tests/test_web_search.py](file:///d:/IEC_Project_01_Rag_System/tests/test_web_search.py)
  - [evals/web_search_golden_dataset.json](file:///d:/IEC_Project_01_Rag_System/evals/web_search_golden_dataset.json)
  - [evals/run_web_eval.py](file:///d:/IEC_Project_01_Rag_System/evals/run_web_eval.py)
  - [EVAL.md](file:///d:/IEC_Project_01_Rag_System/EVAL.md)
  - [DESIGN.md](file:///d:/IEC_Project_01_Rag_System/DESIGN.md)
  - [README.md](file:///d:/IEC_Project_01_Rag_System/README.md)
  - [docs/AI_USAGE.md](file:///d:/IEC_Project_01_Rag_System/docs/AI_USAGE.md)

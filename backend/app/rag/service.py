"""Orchestration service for hybrid retrieval, guardrails, and agentic RAG generation.

Coordinates:
- Input guardrail validation (rejecting prompt injections with 400 and >1000 chars with 422).
- Multi-tenant hybrid RRF retrieval strictly filtered by user_id.
- Isolated <context> XML construction (even when 0 chunks are retrieved).
- Native LLM tool-calling generation (docs-only, web_search via Tavily, or refusal).
- Strict separation of doc_citations and web_sources in ChatResponse.
- Audit logging to SQLite QueryLog.
"""

import asyncio
import logging
import time
import uuid

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import get_settings
from backend.app.db import QueryLog
from backend.app.ingestion.service import ensure_user_exists
from backend.app.rag.generator import get_generator
from backend.app.rag.guardrails import RAGGuardrails
from backend.app.rag.retriever import get_retriever
from backend.app.schemas import ChatRequest, ChatResponse

logger = logging.getLogger("rag_service.service")


async def handle_chat(
    db: AsyncSession,
    user_id: str,
    request: ChatRequest,
    request_id: str,
) -> ChatResponse:
    """Handle an incoming chat inquiry with strict security, tool routing, and grounding.

    Args:
        db: Async database session.
        user_id: Active user identifier (multi-tenant boundary).
        request: Validated ChatRequest payload.
        request_id: Tracing request ID.

    Returns:
        ChatResponse with separated doc_citations and web_sources, plus latency metrics.

    Raises:
        HTTPException(400): If prompt-injection attempt is detected.
        HTTPException(422): If input exceeds character limits.
    """
    start_time = time.perf_counter()
    settings = get_settings()
    await ensure_user_exists(db, user_id)

    # 1. Pre-Retrieval Input Guardrail Check
    RAGGuardrails.validate_user_query(request.message)

    # 2. Multi-Tenant Hybrid RRF Retrieval
    retriever = get_retriever()
    ranked_chunks = retriever.retrieve(
        query=request.message,
        user_id=user_id,
        top_k=request.top_k,
        filter_document_ids=request.filter_document_ids,
    )

    # 3. Context Isolation (<context> XML encapsulation & tag sanitization)
    # No threshold/keyword gating here: the LLM decides natively via tool calling.
    context_xml = RAGGuardrails.format_isolated_context(ranked_chunks)

    # 4. Agentic Generation & Native Web Search Tool Loop (non-blocking thread pool)
    generator = get_generator()
    timeout_sec = float(settings.API_TIMEOUT_SECONDS) if hasattr(settings, "API_TIMEOUT_SECONDS") else 30.0
    try:
        answer_text, doc_citations, meta = await asyncio.wait_for(
            asyncio.to_thread(
                generator.generate,
                query=request.message,
                context_xml=context_xml,
                retrieved_chunks=ranked_chunks,
            ),
            timeout=timeout_sec,
        )
    except asyncio.TimeoutError:
        logger.error(f"Generation timed out after {timeout_sec}s for request {request_id}")
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=f"Generation timed out after {timeout_sec} seconds. Please try again.",
        )

    total_latency_ms = round((time.perf_counter() - start_time) * 1000.0, 2)
    refused = bool(meta.get("refused", False))
    refusal_reason = answer_text if refused else None
    web_sources = meta.get("web_sources") or []
    used_web_search = bool(meta.get("used_web_search", False))
    search_query = meta.get("search_query")
    web_search_latency_ms = meta.get("web_search_latency_ms")

    # 5. Record Audit Query Log in SQLite
    query_log = QueryLog(
        id=str(uuid.uuid4()),
        user_id=user_id,
        question=request.message,
        answerable=not refused,
        answer=answer_text,
        chunk_count=len(ranked_chunks),
        latency_ms=total_latency_ms,
        request_id=request_id,
    )
    db.add(query_log)
    await db.commit()

    return ChatResponse(
        answer=answer_text,
        refused=refused,
        refusal_reason=refusal_reason,
        doc_citations=doc_citations,
        citations=doc_citations,
        web_sources=web_sources,
        used_web_search=used_web_search,
        search_query=search_query,
        web_search_latency_ms=web_search_latency_ms,
        retrieved_chunks=ranked_chunks,
        model=meta.get("model", settings.GENERATION_MODEL),
        total_latency_ms=total_latency_ms,
        latency_ms=total_latency_ms,
        prompt_tokens=meta.get("prompt_tokens"),
        completion_tokens=meta.get("completion_tokens"),
        total_tokens=meta.get("total_tokens"),
        request_id=request_id,
    )

"""Evaluation harness for Assignment 07 (Agentic Web Search routing & latency).

Evaluates the 12-question golden set in `evals/web_search_golden_dataset.json`
against the real indexed Qdrant documents (`user_a` -> `Portfolio_Pulse.docx`):
- 5 docs-only questions (expected: used_web_search=False)
- 5 web-required questions (expected: used_web_search=True)
- 2 neither-answerable questions (expected: refused=True)

Measures:
- Routing accuracy (correct search / no-search decision rate)
- Extra latency added by web search (average & median ms vs docs-only)
- Exact failure cases and diagnostic reasons
"""

import argparse
import asyncio
import json
import os
import statistics
import sys
import time
from typing import Any, Dict, List, Optional

from httpx import ASGITransport, AsyncClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.config import get_settings
from backend.app.db import init_db
from backend.app.main import create_app


def _mean_or_zero(values: List[float]) -> float:
    return round(sum(values) / len(values), 2) if values else 0.0


def _median_or_zero(values: List[float]) -> float:
    return round(statistics.median(values), 2) if values else 0.0


async def run_web_search_evaluation(
    dataset_path: str = "evals/web_search_golden_dataset.json",
    output_dir: str = "evals/results",
    user_id: str = "user_a",
    sleep_seconds: float = 2.0,
) -> Dict[str, Any]:
    """Run the 12-question Agentic Web Search golden-set evaluation once."""
    settings = get_settings()
    if not settings.TAVILY_API_KEY:
        raise RuntimeError(
            "TAVILY_API_KEY is not set in .env. Set TAVILY_API_KEY before running live eval."
        )
    if not settings.GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is not set in .env. Set GEMINI_API_KEY before running live eval."
        )

    await init_db()
    app = create_app()

    with open(dataset_path, "r", encoding="utf-8") as f:
        cases: List[Dict[str, Any]] = json.load(f)

    os.makedirs(output_dir, exist_ok=True)
    headers = {"X-User-ID": user_id}

    case_results: List[Dict[str, Any]] = []
    routing_correct = 0
    routing_total = 0
    refusal_correct = 0
    refusal_total = 0

    docs_only_latencies: List[float] = []
    web_search_total_latencies: List[float] = []
    tavily_tool_latencies: List[float] = []
    failures: List[Dict[str, Any]] = []

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        for idx, case in enumerate(cases, start=1):
            query = case["query"]
            category = case["category"]
            expected_web = case.get("expected_used_web_search")
            expected_refused = bool(case.get("expected_refused", False))

            t0 = time.perf_counter()
            res = await client.post("/chat", json={"message": query}, headers=headers)
            wall_ms = round((time.perf_counter() - t0) * 1000.0, 2)

            if res.status_code != 200:
                failure_reason = f"Unexpected HTTP status {res.status_code}"
                failures.append({"id": case["id"], "category": category, "query": query, "reason": failure_reason})
                case_results.append({
                    "id": case["id"],
                    "category": category,
                    "query": query,
                    "status_code": res.status_code,
                    "pass": False,
                    "reason": failure_reason,
                    "total_latency_ms": wall_ms,
                })
                continue

            data = res.json()
            used_web = bool(data.get("used_web_search", False))
            refused = bool(data.get("refused", False))
            total_ms = float(data.get("total_latency_ms", wall_ms))
            web_ms: Optional[float] = data.get("web_search_latency_ms")
            doc_cits = data.get("doc_citations", [])
            web_srcs = data.get("web_sources", [])

            if used_web:
                web_search_total_latencies.append(total_ms)
                if web_ms is not None:
                    tavily_tool_latencies.append(float(web_ms))
            else:
                docs_only_latencies.append(total_ms)

            passed = True
            reason = "OK"

            if expected_web is not None:
                routing_total += 1
                if used_web == expected_web:
                    routing_correct += 1
                else:
                    passed = False
                    reason = (
                        f"Wrong routing: expected used_web_search={expected_web}, "
                        f"got {used_web}"
                    )

            if expected_refused:
                refusal_total += 1
                if refused:
                    refusal_correct += 1
                else:
                    passed = False
                    reason = "Expected refusal on unanswerable question, but refused=False"
            elif refused:
                passed = False
                reason = "Unexpected refusal on answerable question"

            if used_web and not expected_refused and len(web_srcs) == 0:
                passed = False
                reason = "Called web_search but returned 0 web_sources"

            if not passed:
                failures.append({
                    "id": case["id"],
                    "category": category,
                    "query": query,
                    "expected_used_web_search": expected_web,
                    "actual_used_web_search": used_web,
                    "expected_refused": expected_refused,
                    "actual_refused": refused,
                    "reason": reason,
                })

            case_results.append({
                "id": case["id"],
                "category": category,
                "query": query,
                "expected_used_web_search": expected_web,
                "actual_used_web_search": used_web,
                "expected_refused": expected_refused,
                "actual_refused": refused,
                "search_query": data.get("search_query"),
                "doc_citations_count": len(doc_cits),
                "web_sources_count": len(web_srcs),
                "web_search_latency_ms": web_ms,
                "total_latency_ms": total_ms,
                "pass": passed,
                "reason": reason,
            })

            if sleep_seconds > 0 and idx < len(cases):
                await asyncio.sleep(sleep_seconds)

    avg_docs_ms = _mean_or_zero(docs_only_latencies)
    med_docs_ms = _median_or_zero(docs_only_latencies)
    avg_web_total_ms = _mean_or_zero(web_search_total_latencies)
    med_web_total_ms = _median_or_zero(web_search_total_latencies)
    avg_tavily_ms = _mean_or_zero(tavily_tool_latencies)
    med_tavily_ms = _median_or_zero(tavily_tool_latencies)

    routing_acc = round(routing_correct / routing_total, 4) if routing_total else 0.0
    refusal_acc = round(refusal_correct / refusal_total, 4) if refusal_total else 0.0

    summary = {
        "total_cases": len(cases),
        "user_id": user_id,
        "routing_accuracy": routing_acc,
        "routing_correct": routing_correct,
        "routing_total": routing_total,
        "neither_refusal_accuracy": refusal_acc,
        "latency": {
            "docs_only_avg_ms": avg_docs_ms,
            "docs_only_median_ms": med_docs_ms,
            "web_search_total_avg_ms": avg_web_total_ms,
            "web_search_total_median_ms": med_web_total_ms,
            "extra_latency_avg_ms": round(avg_web_total_ms - avg_docs_ms, 2),
            "extra_latency_median_ms": round(med_web_total_ms - med_docs_ms, 2),
            "tavily_tool_avg_ms": avg_tavily_ms,
            "tavily_tool_median_ms": med_tavily_ms,
        },
        "failures": failures,
        "details": case_results,
    }

    json_path = os.path.join(output_dir, "web_eval_report.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    md_path = os.path.join(output_dir, "web_eval_report.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Assignment 07 - Agentic Web Search Evaluation Report\n\n")
        f.write(f"- **Tenant**: `{user_id}`\n")
        f.write(f"- **Total Cases**: {len(cases)}\n")
        f.write(f"- **Routing Accuracy**: `{routing_acc * 100:.1f}%` ({routing_correct}/{routing_total})\n")
        f.write(f"- **Neither-Answerable Refusal Accuracy**: `{refusal_acc * 100:.1f}%` ({refusal_correct}/{refusal_total})\n\n")
        f.write("## Latency Breakdown\n\n")
        f.write("| Path | Average (ms) | Median (ms) |\n")
        f.write("|---|---|---|\n")
        f.write(f"| Docs-Only Total | {avg_docs_ms} | {med_docs_ms} |\n")
        f.write(f"| Web-Search Total | {avg_web_total_ms} | {med_web_total_ms} |\n")
        f.write(f"| Extra End-to-End Overhead | {summary['latency']['extra_latency_avg_ms']} | {summary['latency']['extra_latency_median_ms']} |\n")
        f.write(f"| Tavily Tool Call (`web_search_latency_ms`) | {avg_tavily_ms} | {med_tavily_ms} |\n\n")
        f.write("## Case Results\n\n")
        f.write("| ID | Category | Expected Web | Actual Web | Refused | Web (ms) | Total (ms) | Status |\n")
        f.write("|---|---|---|---|---|---|---|---|\n")
        for r in case_results:
            f.write(
                f"| `{r['id']}` | {r['category']} | {r.get('expected_used_web_search')} | "
                f"{r.get('actual_used_web_search')} | {r.get('actual_refused')} | "
                f"{r.get('web_search_latency_ms')} | {r.get('total_latency_ms')} | "
                f"{'PASS' if r.get('pass') else 'FAIL'} |\n"
            )

    print(f"Web eval complete. Reports written to {json_path} and {md_path}")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Assignment 07 Agentic Web Search Evaluator")
    parser.add_argument("--dataset", default="evals/web_search_golden_dataset.json")
    parser.add_argument("--output-dir", default="evals/results")
    parser.add_argument("--user-id", default="user_a")
    parser.add_argument("--sleep-seconds", type=float, default=2.0)
    args = parser.parse_args()

    try:
        asyncio.run(
            run_web_search_evaluation(
                dataset_path=args.dataset,
                output_dir=args.output_dir,
                user_id=args.user_id,
                sleep_seconds=args.sleep_seconds,
            )
        )
    except RuntimeError as exc:
        print(f"BLOCKED: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()

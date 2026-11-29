import asyncio
import os

os.environ.setdefault("HF_HOME", "/tmp/huggingface")
os.environ.setdefault("TORCH_HOME", "/tmp/torch")
os.environ.setdefault("SENTENCE_TRANSFORMERS_HOME", "/tmp/sentence_transformers")

import gradio as gr
import uvicorn
from fastapi.responses import RedirectResponse
from backend.app.main import app

if not any(getattr(r, "path", None) == "/" for r in app.routes):
    @app.get("/", include_in_schema=False)
    def _root_redirect():
        return RedirectResponse(url="/ui/")
from fastapi.responses import HTMLResponse

with gr.Blocks(title="Production RAG Service") as demo:
    gr.Markdown("# Production RAG Service")

HOME_HTML = (
    "<html><body style='font-family:sans-serif;padding:2rem'>"
    "<h2>Production RAG Service</h2>"
    "<p><a href='/ui/'>Open 3-Column RAG Workspace (/ui/)</a></p>"
    "<p><a href='/docs'>Open Swagger API Docs (/docs)</a></p>"
    "</body></html>"
)

def wire_fastapi() -> None:
    skip = {"/", "/docs", "/openapi.json", "/redoc"}
    demo.app.router.routes = [
        r for r in demo.app.router.routes
        if getattr(r, "path", "") not in skip
        and "{path" not in getattr(r, "path", "")
    ]
    @demo.app.get("/", include_in_schema=False)
    async def _hf_root() -> HTMLResponse:
        return HTMLResponse(HOME_HTML)
    demo.app.mount("/", app)

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        ssr_mode=False,
        prevent_thread_lock=True,
    )
    loop = asyncio.new_event_loop()
    ctx = app.router.lifespan_context(app)
    loop.run_until_complete(ctx.__aenter__())
    wire_fastapi()
    demo.block_thread()

import asyncio
import os

os.environ.setdefault("HF_HOME", "/tmp/huggingface")
os.environ.setdefault("TORCH_HOME", "/tmp/torch")
os.environ.setdefault("SENTENCE_TRANSFORMERS_HOME", "/tmp/sentence_transformers")

try:
    import spaces
except ImportError:
    spaces = None

import gradio as gr
from fastapi.responses import HTMLResponse
import torch
torch.cuda.is_available = lambda: False
torch.cuda.device_count = lambda: 0
os.environ.setdefault("EMBEDDING_DEVICE", "cpu")
from backend.app.main import app

def _gpu_ping() -> str:
    return "ZeroGPU runtime ready"

gpu_ping = spaces.GPU(_gpu_ping) if spaces is not None else _gpu_ping

with gr.Blocks(title="Production RAG Service") as demo:
    gr.Markdown(
        "# Production RAG Service\n"
        "- **3-Column RAG Workspace:** [`/ui/`](/ui/)\n"
        "- **Swagger API Documentation:** [`/docs`](/docs)"
    )
    ping_btn = gr.Button("Verify ZeroGPU")
    ping_out = gr.Textbox(label="ZeroGPU Status", interactive=False)
    ping_btn.click(fn=gpu_ping, outputs=ping_out)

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

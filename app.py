import asyncio
import gradio as gr
from main import app as fastapi_app

with gr.Blocks(title="Production RAG Service") as demo:
    gr.Markdown(
        "# Production RAG Service\n"
        "- **3-Column RAG Workspace:** [`/ui/`](/ui/)\n"
        "- **Swagger API Documentation:** [`/docs`](/docs)"
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", prevent_thread_lock=True)
    loop = asyncio.new_event_loop()
    loop.run_until_complete(fastapi_app.router.startup())
    hidden = {"/docs", "/openapi.json", "/redoc"}
    demo.app.router.routes = [
        r for r in demo.app.router.routes
        if getattr(r, "path", None) not in hidden
    ]
    demo.app.mount("/", fastapi_app)
    demo.block_thread()

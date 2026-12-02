"""API de MarkItDown (Microsoft) lista para desplegar en la nube."""
import os
import secrets
import tempfile

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from markitdown import MarkItDown

API_KEY = os.environ.get("API_KEY", "")
MAX_BYTES = int(os.environ.get("MAX_MB", "25")) * 1024 * 1024

app = FastAPI(title="MarkItDown API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
md = MarkItDown()


def _convert(data: bytes) -> str:
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(data)
        path = tmp.name
    try:
        return md.convert(path).text_content
    finally:
        os.unlink(path)


@app.get("/")
def health():
    return {"status": "ok", "service": "markitdown"}


@app.post("/convert", response_class=PlainTextResponse)
async def convert(request: Request):
    if not API_KEY:
        raise HTTPException(500, "Falta configurar la variable de entorno API_KEY en el servidor.")
    if not secrets.compare_digest(request.headers.get("x-api-key", ""), API_KEY):
        raise HTTPException(401, "API key incorrecta.")
    if int(request.headers.get("content-length", 0)) > MAX_BYTES:
        raise HTTPException(413, f"El PDF supera {MAX_BYTES // 1024 // 1024} MB.")
    data = await request.body()
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "PDF demasiado grande.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(400, "El archivo no es un PDF.")
    try:
        text = await run_in_threadpool(_convert, data)
    except Exception as e:  # noqa: BLE001
        raise HTTPException(500, f"Error al convertir: {e}")
    return PlainTextResponse(text, media_type="text/markdown; charset=utf-8")


if __name__ == "__main__":
    # Hugging Face (SDK Gradio) y ejecución local: arranca el servidor en el puerto 7860
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 7860)))

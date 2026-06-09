"""Uvicorn launcher shared by ``python -m elecshop.web`` and ``--serve``."""

from __future__ import annotations


def serve(host: str = "127.0.0.1", port: int = 8000, *, reload: bool = False) -> None:
    """Start the ASGI server hosting :func:`elecshop.web.create_app`."""
    import uvicorn

    print(f"⚡  Electronic Shop web app → http://{host}:{port}  (Ctrl+C to stop)")
    uvicorn.run(
        "elecshop.web.app:create_app",
        factory=True,
        host=host,
        port=port,
        reload=reload,
        log_level="info",
    )


def main() -> None:
    """Console-script entry point (``elecshop-web``)."""
    from ..config import load_config

    config = load_config()
    serve(config.web_host, config.web_port)

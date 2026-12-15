"""REST API (FastAPI). Dokumentasi interaktif otomatis di /docs (Swagger) dan /redoc."""

from __future__ import annotations

import asyncio
import contextlib
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from fatabayyanu import __version__
from fatabayyanu.config import Settings, get_settings
from fatabayyanu.core.messages_id import ABOUT_TABAYYUN, IDENTIFICATION_REFUSAL, PRIVACY_POLICY
from fatabayyanu.core.pipeline import AnalysisPipeline
from fatabayyanu.privacy.guards import ConsentRequiredError, RateLimiter, is_identification_request
from fatabayyanu.schemas import AnalysisReport, ReviewRequest, ReviewTicket

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("fatabayyanu.api")


def create_app(pipeline: AnalysisPipeline | None = None, settings: Settings | None = None,
               warmup: bool = True) -> FastAPI:
    settings = settings or get_settings()
    state: dict = {"pipeline": pipeline, "models": {}}
    limiter = RateLimiter(settings.rate_limit_per_minute)

    async def sweeper():
        while True:
            await asyncio.sleep(60)
            removed = state["pipeline"].storage.sweep_expired()
            if removed:
                logger.info("TTL sweeper menghapus %d file kedaluwarsa", removed)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        if state["pipeline"] is None:
            state["pipeline"] = AnalysisPipeline(settings)
        if warmup:
            state["models"] = await run_in_threadpool(state["pipeline"].warmup)
            logger.info("Status model: %s", state["models"])
        task = asyncio.create_task(sweeper())
        yield
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await task

    app = FastAPI(
        title="Fatabayyanu API",
        version=__version__,
        description="API verifikasi deepfake & media manipulasi berbasis prinsip tabayyun (QS. Al-Hujurat: 6).",
        lifespan=lifespan,
    )

    @app.get("/", include_in_schema=False)
    def root():
        from fastapi.responses import RedirectResponse

        return RedirectResponse("/docs")

    @app.get("/v1/health", tags=["sistem"])
    def health():
        engine = state["pipeline"].engine if state["pipeline"] else None
        return {
            "status": "ok", "version": __version__, "models": state["models"],
            "thresholds": None if engine is None else {
                "tau_low": engine.tau_low, "tau_high": engine.tau_high, "temperature": engine.temperature},
            "media_ttl_seconds": settings.media_ttl_seconds,
            "max_upload_mb": settings.max_upload_mb,
        }

    @app.get("/v1/about", tags=["edukasi"])
    def about():
        return {"tabayyun": ABOUT_TABAYYUN, "privacy_policy": PRIVACY_POLICY}

    @app.post("/v1/analyze", response_model=AnalysisReport, tags=["analisis"])
    async def analyze(
        file: UploadFile = File(..., description="Foto, audio/voice note, atau video"),
        consent: bool = Form(False, description="Wajib true: pengguna menyetujui kebijakan privasi"),
        caption: str | None = Form(None, description="Teks/klaim yang menyertai media (opsional)"),
        channel: str = Form("api"),
        user_ref: str | None = Form(None, description="ID pengguna kanal; disimpan dalam bentuk hash"),
    ):
        if not consent:
            raise HTTPException(status_code=403, detail="Persetujuan kebijakan privasi diperlukan (consent=true).")
        if caption and is_identification_request(caption):
            raise HTTPException(status_code=422, detail=IDENTIFICATION_REFUSAL)
        if not limiter.allow(user_ref or "anon"):
            raise HTTPException(status_code=429, detail="Terlalu banyak permintaan. Coba lagi dalam 1 menit.")
        data = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
        if len(data) > settings.max_upload_mb * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"Ukuran file melebihi {settings.max_upload_mb} MB.")
        if not data:
            raise HTTPException(status_code=400, detail="File kosong.")
        try:
            return await run_in_threadpool(
                state["pipeline"].analyze, data, consent=consent, filename=file.filename,
                content_type=file.content_type, caption=caption, channel=channel, user_ref=user_ref,
            )
        except ConsentRequiredError as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc
        finally:
            del data  # media tidak dipertahankan di memori lebih lama dari perlu

    @app.post("/v1/report", response_model=ReviewTicket, tags=["human-in-the-loop"])
    def report(req: ReviewRequest):
        audit = state["pipeline"].audit
        if not audit.exists(req.analysis_id):
            raise HTTPException(status_code=404, detail="analysis_id tidak ditemukan")
        ticket = audit.create_ticket(req.analysis_id, req.reason)
        return ReviewTicket(ticket_id=ticket, analysis_id=req.analysis_id, status="menunggu_tinjauan")

    @app.post("/v1/forget", tags=["privasi"])
    def forget(user_ref: str = Form(...)):
        """Hak penghapusan: lepaskan kaitan seluruh riwayat analisis dari pengguna ini."""
        from fatabayyanu.privacy.guards import anonymize_user

        n = state["pipeline"].audit.delete_user(anonymize_user(user_ref, settings.user_hash_secret) or "")
        return {"anonymized_records": n}

    return app


def main() -> None:
    import uvicorn

    uvicorn.run(create_app(), host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()

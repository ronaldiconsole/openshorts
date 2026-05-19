"""Script-to-Video FastAPI sub-app. Mounted at /stv in main app."""

import os
import uuid
import asyncio
import shutil
import time
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .models import VideoRequest, ImageGenerateRequest, StockSearchRequest
from .pipeline import ScriptToVideoPipeline
from .tts_engine import TTSEngine
from .ai_image_generator import AIImageGenerator
from .stock_image import StockImageSearch


# Job storage
stv_jobs: dict = {}
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads", "stv")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output", "stv")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    cleanup_task = asyncio.create_task(_cleanup_old_jobs())
    yield
    cleanup_task.cancel()


stv_app = FastAPI(title="Script to Video API", lifespan=lifespan)

stv_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount output directory for serving videos
stv_app.mount("/output", StaticFiles(directory=OUTPUT_DIR), name="output")


async def _cleanup_old_jobs():
    """Remove jobs older than 1 hour."""
    while True:
        await asyncio.sleep(300)
        now = time.time()
        expired = [jid for jid, jdata in stv_jobs.items()
                   if now - jdata.get("created_at", now) > 3600]
        for jid in expired:
            job = stv_jobs.pop(jid, None)
            if job and job.get("output_dir") and os.path.exists(job["output_dir"]):
                shutil.rmtree(job["output_dir"], ignore_errors=True)


def _get_api_keys(request: Request) -> dict:
    """Extract API keys and base URLs from request headers."""
    return {
        "openai_key": request.headers.get("X-Openai-Key") or os.environ.get("OPENAI_API_KEY"),
        "openai_base_url": request.headers.get("X-Openai-Base-Url") or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        "elevenlabs_key": request.headers.get("X-Elevenlabs-Key") or os.environ.get("ELEVENLABS_API_KEY"),
        "elevenlabs_base_url": request.headers.get("X-Elevenlabs-Base-Url") or os.environ.get("ELEVENLABS_BASE_URL", "https://api.elevenlabs.io"),
        "unsplash_key": request.headers.get("X-Unsplash-Key") or os.environ.get("UNSPLASH_ACCESS_KEY"),
        "unsplash_base_url": request.headers.get("X-Unsplash-Base-Url") or os.environ.get("UNSPLASH_BASE_URL", "https://api.unsplash.com"),
        "pexels_key": request.headers.get("X-Pexels-Key") or os.environ.get("PEXELS_API_KEY"),
        "pexels_base_url": request.headers.get("X-Pexels-Base-Url") or os.environ.get("PEXELS_BASE_URL", "https://api.pexels.com"),
    }


# === Endpoints ===

@stv_app.post("/create")
async def create_video(
    request: Request,
    body: VideoRequest,
):
    """Submit a script-to-video job."""
    job_id = str(uuid.uuid4())
    job_output_dir = os.path.join(OUTPUT_DIR, job_id)
    os.makedirs(job_output_dir, exist_ok=True)

    keys = _get_api_keys(request)

    stv_jobs[job_id] = {
        "status": "queued",
        "progress": 0,
        "current_step": "Queued...",
        "logs": ["Job created"],
        "result": None,
        "created_at": time.time(),
        "output_dir": job_output_dir,
    }

    # Process in background
    asyncio.create_task(_process_job(job_id, body, keys, job_output_dir))

    return {"job_id": job_id, "status": "queued"}


async def _process_job(job_id: str, body: VideoRequest, keys: dict, output_dir: str):
    """Background task to process a video job."""
    job = stv_jobs.get(job_id)
    if not job:
        return

    job["status"] = "processing"

    def progress_callback(current, total, step):
        job["progress"] = int((current / total) * 100)
        job["current_step"] = step
        job["logs"].append(step)

    try:
        pipeline = ScriptToVideoPipeline(config=keys)
        result_path = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: pipeline.process_video(body, output_dir, progress_callback=progress_callback)
        )

        job["status"] = "completed"
        job["progress"] = 100
        job["current_step"] = "Complete!"
        job["result"] = {
            "video_url": f"/stv/output/{job_id}/{os.path.basename(result_path)}",
            "duration": sum(s.duration for s in body.scenes),
        }
        job["logs"].append("Video generation complete!")

    except Exception as e:
        job["status"] = "failed"
        job["current_step"] = f"Failed: {str(e)}"
        job["logs"].append(f"Error: {str(e)}")


@stv_app.get("/status/{job_id}")
async def get_status(job_id: str):
    """Poll job status."""
    if job_id not in stv_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    job = stv_jobs[job_id]
    return {
        "status": job["status"],
        "progress": job["progress"],
        "current_step": job["current_step"],
        "logs": job["logs"],
        "result": job["result"],
    }


@stv_app.post("/generate-image")
async def generate_image(
    request: Request,
    body: ImageGenerateRequest,
):
    """Generate an image via DALL-E 3."""
    keys = _get_api_keys(request)
    if not keys["openai_key"]:
        raise HTTPException(status_code=400, detail="OpenAI API key required")

    try:
        gen = AIImageGenerator(api_key=keys["openai_key"], base_url=keys["openai_base_url"])
        result = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: gen.generate_image(body.prompt, body.style, body.aspect_ratio.value)
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@stv_app.get("/stock-search")
async def stock_search(
    request: Request,
    q: str = "",
    provider: str = "unsplash",
    limit: int = 10,
):
    """Search stock images."""
    keys = _get_api_keys(request)
    try:
        searcher = StockImageSearch(
            unsplash_key=keys["unsplash_key"],
            pexels_key=keys["pexels_key"],
            unsplash_base_url=keys["unsplash_base_url"],
            pexels_base_url=keys["pexels_base_url"],
        )
        results = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: searcher.search(q, provider, limit)
        )
        return {"images": results}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@stv_app.get("/voices")
async def list_voices(request: Request, provider: str = "elevenlabs"):
    """List available TTS voices."""
    keys = _get_api_keys(request)
    try:
        engine = TTSEngine(
            elevenlabs_key=keys["elevenlabs_key"],
            openai_key=keys["openai_key"],
            elevenlabs_base_url=keys["elevenlabs_base_url"],
            openai_base_url=keys["openai_base_url"],
        )
        voices = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: engine.list_voices(provider)
        )
        return {"voices": voices}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@stv_app.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):
    """Upload a custom image for a scene."""
    file_id = str(uuid.uuid4())
    ext = os.path.splitext(file.filename or "image.jpg")[1] or ".jpg"
    filename = f"{file_id}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    with open(filepath, "wb") as f:
        content = await file.read()
        f.write(content)

    return {"file_id": file_id, "url": f"/stv/uploads/{filename}"}

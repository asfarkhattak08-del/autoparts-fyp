import io, time
from typing import List
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from app.matcher import Matcher

app = FastAPI(title="Auto Parts Identification API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

matcher = Matcher()  # loaded once when the server starts


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/identify")
async def identify(files: List[UploadFile] = File(...)):
    start = time.time()
    images = []
    for f in files:
        try:
            images.append(Image.open(io.BytesIO(await f.read())).convert("RGB"))
        except Exception:
            raise HTTPException(status_code=400, detail=f"'{f.filename}' is not a valid image")
    matches = matcher.identify(images)
    return {
        "images_received": len(images),
        "response_time_ms": round((time.time() - start) * 1000),
        "best_match": matches[0],
        "matches": matches,
    }

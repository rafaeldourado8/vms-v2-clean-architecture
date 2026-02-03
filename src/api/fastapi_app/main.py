from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from .routes import plugins, streaming, clips, lpr, admin, recordings, auth, lgpd
from src.core.infrastructure.metrics import get_metrics

app = FastAPI(title="VMS v2 API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(plugins.router)
app.include_router(streaming.router)
app.include_router(clips.router)
app.include_router(lpr.router)
app.include_router(admin.router)
app.include_router(recordings.router)
app.include_router(auth.router)
app.include_router(lgpd.router)

@app.get("/")
async def root():
    return {"message": "VMS v2 API", "version": "2.0.0"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/metrics")
async def metrics():
    return Response(content=get_metrics(), media_type="text/plain")


from fastapi import FastAPI
from datetime import datetime, timezone

app = FastAPI(
    title="PulseBridge API",
    description="High-throughput HL7/FHIR telemetry pipeline",
    version="0.1.0"
)


@app.get("/")
async def root():
    return {
        "application": "PulseBridge",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

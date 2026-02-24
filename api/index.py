from fastapi import FastAPI
from fastapi.responses import FileResponse
from status_tracker import StatusMonitor
import os

app = FastAPI()

OPENAI_STATUS_URL = "https://status.openai.com/api/v2/summary.json"
monitor = StatusMonitor([OPENAI_STATUS_URL])

@app.get("/")
async def root():
    return FileResponse("index.html")

@app.get("/api/status")
async def get_status():
    status = await monitor.fetch_current_status()
    return status

@app.get("/api/health")
def health_check():
    return {"status": "healthy"}

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

BASE_DIR = Path(__file__).resolve().parent.parent
METRICS_DIR = BASE_DIR / "data" / "metrics"

app = FastAPI(
    title="AgenticOps API",
    description="Infrastructure monitoring and analytics API",
    version="0.1.0"
)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "dashboard" / "static"),
    name="static"
)

templates = Jinja2Templates(
    directory=BASE_DIR / "dashboard" / "templates"
)


def get_latest_snapshot():

    files = sorted(METRICS_DIR.glob("*.json"))

    if not files:
        raise HTTPException(
            status_code=404,
            detail="No metrics snapshots available"
        )

    try:
        with files[-1].open() as file:
            return json.load(file)

    except (OSError, json.JSONDecodeError):
        raise HTTPException(
            status_code=500,
            detail="Unable to read latest metrics snapshot"
        )


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


@app.get("/api/health")
def health():

    snapshot = get_latest_snapshot()

    return {
        "timestamp": snapshot["timestamp"],
        "nodes": snapshot["inventory"]["nodes"]
    }


@app.get("/api/vms")
def virtual_machines():

    snapshot = get_latest_snapshot()
    vms = snapshot["inventory"]["vms"]

    return {
        "timestamp": snapshot["timestamp"],
        "total": len(vms),
        "vms": vms
    }


@app.get("/api/metrics")
def metrics():

    snapshot = get_latest_snapshot()

    return {
        "timestamp": snapshot["timestamp"],
        "inventory": snapshot["inventory"]
    }


@app.get("/api/alerts")
def alerts():

    snapshot = get_latest_snapshot()
    alert_list = snapshot.get("alerts", [])

    return {
        "timestamp": snapshot["timestamp"],
        "total": len(alert_list),
        "alerts": alert_list
    }


@app.get("/api/history")
def history(limit: int = 20):

    if limit < 1 or limit > 1000:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 1000"
        )

    files = sorted(METRICS_DIR.glob("*.json"))[-limit:]
    snapshots = []

    for filepath in files:
        try:
            with filepath.open() as file:
                snapshots.append(json.load(file))
        except (OSError, json.JSONDecodeError):
            continue

    return {
        "count": len(snapshots),
        "snapshots": snapshots
    }

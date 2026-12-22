import json
import secrets
import time
from pathlib import Path

from fastapi import APIRouter, Depends, FastAPI, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import db
from app.config import settings
from app.poller import poll_once

app = FastAPI(title="AI customer support")
security = HTTPBasic(auto_error=False)


def require_login(credentials: HTTPBasicCredentials | None = Depends(security)) -> None:
    valid = (
        credentials is not None
        and settings.dashboard_password != ""
        and secrets.compare_digest(credentials.username.encode(), settings.dashboard_username.encode())
        and secrets.compare_digest(credentials.password.encode(), settings.dashboard_password.encode())
    )
    if not valid:
        raise HTTPException(status_code=401, detail="Wrong username or password")


class EntryUpdate(BaseModel):
    title: str
    content: str


api = APIRouter(prefix="/api", dependencies=[Depends(require_login)])


@api.get("/login")
def login() -> dict:
    return {"ok": True}


@api.get("/events")
def events() -> list[dict]:
    return db.list_events()


@api.get("/tickets")
def tickets() -> list[dict]:
    return db.list_tickets()


@api.get("/tickets/{ticket_id}/messages")
def ticket_messages(ticket_id: int) -> list[dict]:
    return db.list_messages(ticket_id)


@api.get("/knowledge-base")
def knowledge_base() -> list[dict]:
    return db.list_knowledge_base()


@api.put("/knowledge-base/{entry_id}")
def update_entry(entry_id: int, update: EntryUpdate) -> dict:
    entry = db.update_knowledge_base_entry(entry_id, update.title, update.content)
    if entry is None:
        raise HTTPException(status_code=404, detail="Entry not found")
    return entry


@api.post("/poll")
def poll() -> dict:
    return {"messages": poll_once()}


@api.get("/system-health")
def system_health() -> dict:
    # Check the database with a lightweight query.
    try:
        with db.connect() as conn:
            conn.execute("select 1")
        database = {"status": "connected"}
    except Exception:
        database = {"status": "disconnected"}

    # The poller writes this heartbeat after each polling cycle.
    heartbeat_path = Path("/tmp/supportflow-poller-heartbeat.json")
    poller = {"status": "unknown", "last_poll": None, "age_seconds": None}
    if heartbeat_path.exists():
        try:
            heartbeat = json.loads(heartbeat_path.read_text())
            last_poll = float(heartbeat["timestamp"])
            age = max(0, int(time.time() - last_poll))
            stale_after = max(90, settings.poll_interval_seconds * 3)
            poller = {
                "status": (
                    "running"
                    if age <= stale_after and heartbeat.get("status") == "ok"
                    else "error" if heartbeat.get("status") == "error"
                    else "stale"
                ),
                "last_poll": heartbeat.get("checked_at"),
                "age_seconds": age,
                "error": heartbeat.get("error"),
            }
        except (OSError, ValueError, KeyError, TypeError):
            poller = {"status": "unknown", "last_poll": None, "age_seconds": None}

    return {
        "backend": {"status": "healthy"},
        "database": database,
        "poller": poller,
    }


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


app.include_router(api)

# The built dashboard. Mounted last, so the API routes above take precedence.
dashboard = Path(__file__).resolve().parent.parent / "dashboard" / "dist"
if dashboard.exists():
    app.mount("/", StaticFiles(directory=dashboard, html=True), name="dashboard")
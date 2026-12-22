import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path

from app.config import settings
from app.gmail import Gmail
from app.pipeline import handle_message

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("poller")
HEARTBEAT_PATH = Path("/tmp/supportflow-poller-heartbeat.json")


def write_heartbeat(status: str, error: str | None = None) -> None:
    payload = {
        "status": status,
        "timestamp": time.time(),
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "error": error,
    }
    temporary_path = HEARTBEAT_PATH.with_suffix(".tmp")
    try:
        temporary_path.write_text(json.dumps(payload))
        temporary_path.replace(HEARTBEAT_PATH)
    except OSError:
        logger.exception("Could not write poller heartbeat")


def poll_once() -> int:
    gmail = Gmail()
    message_ids = gmail.list_new_message_ids()
    for message_id in message_ids:
        try:
            handle_message(gmail, message_id)
        except Exception:
            # One bad email must not stop the loop.
            logger.exception("Failed to process %s", message_id)
    return len(message_ids)


def main() -> None:
    logger.info("Polling every %s seconds", settings.poll_interval_seconds)
    while True:
        try:
            count = poll_once()
            write_heartbeat("ok")
            if count:
                logger.info("Handled %s new messages", count)
        except Exception as exc:
            write_heartbeat("error", str(exc)[:500])
            logger.exception("Poll failed")
        time.sleep(settings.poll_interval_seconds)


if __name__ == "__main__":
    main()
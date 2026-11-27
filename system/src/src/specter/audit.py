import json
from pathlib import Path
from datetime import datetime, timezone


LOG_DIR = Path("logs")
AUDIT_FILE = LOG_DIR / "audit.jsonl"


def record_event(
    event,
    engagement_id=None,
    details=None
):
    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    record = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "event": event,
        "engagement_id": engagement_id,
        "details": details or {}
    }

    with AUDIT_FILE.open(
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            json.dumps(record) + "\n"
        )

    return record


def read_events():
    if not AUDIT_FILE.exists():
        return []

    events = []

    with AUDIT_FILE.open(
        encoding="utf-8"
    ) as file:

        for line in file:
            if not line.strip():
                continue

            try:
                events.append(
                    json.loads(line)
                )
            except json.JSONDecodeError:
                continue

    return events

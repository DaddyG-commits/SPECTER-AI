import json
import re
from pathlib import Path
from datetime import datetime, timezone


ENGAGEMENT_DIR = Path("data/engagements")


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def validate_engagement_id(value):
    if not re.fullmatch(r"[A-Za-z0-9_-]{3,64}", value):
        raise ValueError("Invalid engagement ID.")

    return value


def engagement_path(engagement_id):
    engagement_id = validate_engagement_id(
        engagement_id
    )

    return ENGAGEMENT_DIR / f"{engagement_id}.json"


def create_engagement(
    engagement_id,
    client_name,
    targets,
    exclusions=None,
    notes=""
):
    if not client_name.strip():
        raise ValueError("Client name is required.")

    if not targets:
        raise ValueError("At least one target is required.")

    record = {
        "engagement_id": engagement_id,
        "client_name": client_name.strip(),
        "targets": targets,
        "excluded_hosts": exclusions or [],
        "notes": notes,
        "created_at": utc_now(),
        "authorization_confirmed": False,
        "authorization_timestamp": None,
        "status": "pending"
    }

    path = engagement_path(engagement_id)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if path.exists():
        raise FileExistsError(
            f"Engagement already exists: {engagement_id}"
        )

    path.write_text(
        json.dumps(record, indent=2),
        encoding="utf-8"
    )

    return record


def load_engagement(engagement_id):
    path = engagement_path(engagement_id)

    if not path.exists():
        raise FileNotFoundError(
            f"Engagement not found: {engagement_id}"
        )

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def save_engagement(record):
    path = engagement_path(
        record["engagement_id"]
    )

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    path.write_text(
        json.dumps(record, indent=2),
        encoding="utf-8"
    )


def list_engagements():
    ENGAGEMENT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    records = []

    for path in ENGAGEMENT_DIR.glob("*.json"):
        try:
            records.append(
                json.loads(
                    path.read_text(encoding="utf-8")
                )
            )
        except (OSError, json.JSONDecodeError):
            continue

    return records

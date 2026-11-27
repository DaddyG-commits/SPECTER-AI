import json
import uuid

from pathlib import Path
from datetime import datetime, timezone


EVIDENCE_DIR = Path("data/evidence")


def save_evidence(
    engagement_id,
    finding
):
    evidence_id = str(
        uuid.uuid4()
    )

    record = {
        "evidence_id": evidence_id,
        "engagement_id": engagement_id,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "finding": finding
    }

    directory = EVIDENCE_DIR / engagement_id

    directory.mkdir(
        parents=True,
        exist_ok=True
    )

    path = directory / f"{evidence_id}.json"

    path.write_text(
        json.dumps(record, indent=2),
        encoding="utf-8"
    )

    return record


def list_evidence(engagement_id):
    directory = EVIDENCE_DIR / engagement_id

    if not directory.exists():
        return []

    records = []

    for path in directory.glob("*.json"):

        try:
            records.append(
                json.loads(
                    path.read_text(
                        encoding="utf-8"
                    )
                )
            )

        except (
            OSError,
            json.JSONDecodeError
        ):
            continue

    return records

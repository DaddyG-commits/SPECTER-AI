from datetime import datetime, timezone

from specter.engagements import (
    load_engagement,
    save_engagement
)

from specter.audit import record_event


def confirm_authorization(
    engagement_id,
    operator_confirmation
):
    engagement = load_engagement(
        engagement_id
    )

    response = operator_confirmation.strip().upper()

    if response not in {"YES", "NO"}:
        raise ValueError(
            "Confirmation must be YES or NO."
        )

    if response == "NO":

        engagement["authorization_confirmed"] = False
        engagement["authorization_timestamp"] = None
        engagement["status"] = "aborted"

        save_engagement(engagement)

        record_event(
            "authorization_denied",
            engagement_id
        )

        return False

    engagement["authorization_confirmed"] = True

    engagement["authorization_timestamp"] = (
        datetime.now(timezone.utc).isoformat()
    )

    engagement["status"] = "authorized"

    save_engagement(engagement)

    record_event(
        "authorization_confirmed",
        engagement_id,
        {
            "client": engagement["client_name"],
            "targets": engagement["targets"]
        }
    )

    return True


def require_authorization(engagement_id):
    engagement = load_engagement(
        engagement_id
    )

    if not engagement.get(
        "authorization_confirmed",
        False
    ):
        raise PermissionError(
            "Operator authorization is required."
        )

    if engagement.get("status") != "authorized":
        raise PermissionError(
            "Engagement is not in an authorized state."
        )

    return engagement

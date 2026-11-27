from specter.approvals import (
    require_authorization
)

from specter.scope import (
    validate_target
)

from specter.assessment import (
    inspect_headers
)

from specter.evidence import (
    save_evidence
)

from specter.audit import (
    record_event
)


def coordinate_header_assessment(
    engagement_id,
    target
):
    engagement = require_authorization(
        engagement_id
    )

    validate_target(
        target,
        engagement
    )

    record_event(
        "coordination_requested",
        engagement_id,
        {
            "target": target,
            "workflow": "header_assessment"
        }
    )

    result = inspect_headers(
        engagement_id,
        target
    )

    evidence = save_evidence(
        engagement_id,
        result
    )

    record_event(
        "evidence_saved",
        engagement_id,
        {
            "evidence_id": evidence["evidence_id"]
        }
    )

    return result

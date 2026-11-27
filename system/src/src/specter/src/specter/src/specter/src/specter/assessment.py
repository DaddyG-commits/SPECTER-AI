import requests

from specter.scope import validate_target
from specter.approvals import require_authorization
from specter.audit import record_event


SECURITY_HEADERS = {
    "Strict-Transport-Security": (
        "Helps enforce HTTPS connections."
    ),
    "Content-Security-Policy": (
        "Helps restrict permitted content sources."
    ),
    "X-Content-Type-Options": (
        "Helps prevent MIME type sniffing."
    ),
    "X-Frame-Options": (
        "Provides legacy framing protection."
    ),
    "Referrer-Policy": (
        "Controls referrer information exposure."
    ),
    "Permissions-Policy": (
        "Restricts selected browser capabilities."
    )
}


def inspect_headers(
    engagement_id,
    url,
    timeout=10
):
    engagement = require_authorization(
        engagement_id
    )

    validate_target(
        url,
        engagement
    )

    record_event(
        "header_assessment_started",
        engagement_id,
        {"target": url}
    )

    response = requests.get(
        url,
        timeout=timeout,
        verify=True,
        allow_redirects=False,
        stream=True,
        headers={
            "User-Agent": "SPECTER-AI-Assessment/1.0"
        }
    )

    try:
        headers = dict(response.headers)

        findings = []

        for header, explanation in SECURITY_HEADERS.items():

            present = header in headers

            findings.append({
                "name": header,
                "status": (
                    "present" if present
                    else "missing"
                ),
                "description": explanation,
                "value": headers.get(header)
            })

        result = {
            "target": url,
            "http_status": response.status_code,
            "redirect": response.headers.get("Location"),
            "headers": findings,
            "assessment": "HTTP response-header review"
        }

        record_event(
            "header_assessment_completed",
            engagement_id,
            {
                "target": url,
                "http_status": response.status_code
            }
        )

        return result

    finally:
        response.close()

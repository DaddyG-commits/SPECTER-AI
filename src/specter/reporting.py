from pathlib import Path

from specter.engagements import (
    load_engagement
)

from specter.evidence import (
    list_evidence
)


REPORT_DIR = Path("data/reports")


def generate_report(engagement_id):
    engagement = load_engagement(
        engagement_id
    )

    evidence = list_evidence(
        engagement_id
    )

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    path = REPORT_DIR / f"{engagement_id}.md"

    lines = [
        "# SPECTER AI Security Assessment",
        "",
        f"**Engagement:** {engagement_id}",
        f"**Client:** {engagement['client_name']}",
        "",
        "## Approved Scope",
        ""
    ]

    for target in engagement["targets"]:
        lines.append(f"- {target}")

    lines.extend([
        "",
        "## Exclusions",
        ""
    ])

    for excluded in engagement.get(
        "excluded_hosts", []
    ):
        lines.append(f"- {excluded}")

    lines.extend([
        "",
        "## Evidence and Assessment Results",
        ""
    ])

    for record in evidence:

        finding = record["finding"]

        lines.extend([
            f"### {record['evidence_id']}",
            "",
            f"**Timestamp:** {record['timestamp']}",
            "",
            "```json",
            __import__("json").dumps(
                finding,
                indent=2
            ),
            "```",
            ""
        ])

    lines.extend([
        "",
        "## Limitations",
        "",
        "- This report reflects the recorded assessment results.",
        "- Findings require technical interpretation.",
        "- The report does not imply that every security weakness was discovered.",
        ""
    ])

    path.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    return path

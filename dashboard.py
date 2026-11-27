import streamlit as st

from specter.engagements import (
    create_engagement,
    list_engagements,
    load_engagement
)

from specter.approvals import (
    confirm_authorization
)

from specter.orchestrator import (
    coordinate_header_assessment
)

from specter.evidence import (
    list_evidence
)

from specter.reporting import (
    generate_report
)

from specter.audit import (
    read_events
)


st.set_page_config(
    page_title="SPECTER AI",
    page_icon="🛡️",
    layout="wide"
)


st.markdown("""
<style>
.stApp {
    background-color: #0b0b14;
    color: #e6e6f0;
}
[data-testid="stSidebar"] {
    background-color: #151326;
}
h1, h2, h3 {
    color: #a78bfa;
}
</style>
""", unsafe_allow_html=True)


st.title("🛡️ SPECTER AI")
st.caption("Authorized Red Team Assessment Platform")


page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Engagements",
        "Authorization",
        "Assessment",
        "Evidence",
        "Reporting",
        "Audit"
    ]
)


engagements = list_engagements()


if page == "Overview":

    st.header("System Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Engagements",
        len(engagements)
    )

    col2.metric(
        "Authorized",
        sum(
            e.get("status") == "authorized"
            for e in engagements
        )
    )

    col3.metric(
        "Pending",
        sum(
            e.get("status") == "pending"
            for e in engagements
        )
    )

    st.subheader("Engagements")

    for engagement in engagements:

        st.write(
            engagement["engagement_id"],
            engagement["client_name"],
            engagement["status"]
        )


elif page == "Engagements":

    st.header("Create Engagement")

    with st.form("create_engagement"):

        engagement_id = st.text_input(
            "Engagement ID",
            placeholder="CLIENT-2026-001"
        )

        client_name = st.text_input(
            "Registered Company"
        )

        targets = st.text_area(
            "Approved target URLs",
            placeholder="https://example.com"
        )

        exclusions = st.text_area(
            "Excluded hostnames",
            placeholder="admin.example.com"
        )

        notes = st.text_area(
            "Engagement notes"
        )

        submitted = st.form_submit_button(
            "Create Engagement"
        )

        if submitted:

            target_list = [
                x.strip()
                for x in targets.splitlines()
                if x.strip()
            ]

            exclusion_list = [
                x.strip()
                for x in exclusions.splitlines()
                if x.strip()
            ]

            try:

                record = create_engagement(
                    engagement_id,
                    client_name,
                    target_list,
                    exclusion_list,
                    notes
                )

                st.success(
                    f"Created: {record['engagement_id']}"
                )

            except Exception as error:

                st.error(str(error))


elif page == "Authorization":

    st.header("Authorization Gate")

    if not engagements:

        st.info(
            "Create an engagement first."
        )

    else:

        selected = st.selectbox(
            "Engagement",
            [
                e["engagement_id"]
                for e in engagements
            ]
        )

        record = load_engagement(
            selected
        )

        st.json(record)

        st.warning(
            "Confirm manually verified authorization "
            "before proceeding."
        )

        response = st.radio(
            "Authorization",
            ["NO", "YES"],
            index=0
        )

        if st.button(
            "Submit Confirmation"
        ):

            try:

                result = confirm_authorization(
                    selected,
                    response
                )

                if result:

                    st.success(
                        "Authorization recorded."
                    )

                else:

                    st.error(
                        "Authorization denied."
                    )

            except Exception as error:

                st.error(str(error))


elif page == "Assessment":

    st.header("Assessment")

    if not engagements:

        st.info(
            "Create an engagement first."
        )

    else:

        selected = st.selectbox(
            "Engagement",
            [
                e["engagement_id"]
                for e in engagements
            ]
        )

        engagement = load_engagement(
            selected
        )

        st.write(
            "Status:",
            engagement["status"]
        )

        target = st.text_input(
            "Target URL"
        )

        st.caption(
            "This initial assessment performs "
            "a limited HTTP response-header review."
        )

        if st.button(
            "Run Header Assessment"
        ):

            try:

                result = (
                    coordinate_header_assessment(
                        selected,
                        target
                    )
                )

                st.json(result)

            except Exception as error:

                st.error(str(error))


elif page == "Evidence":

    st.header("Evidence")

    if engagements:

        selected = st.selectbox(
            "Engagement",
            [
                e["engagement_id"]
                for e in engagements
            ]
        )

        records = list_evidence(
            selected
        )

        if records:

            for record in records:

                with st.expander(
                    record["evidence_id"]
                ):

                    st.json(record)

        else:

            st.info(
                "No evidence records."
            )

    else:

        st.info(
            "No engagements."
        )


elif page == "Reporting":

    st.header("Reporting")

    if engagements:

        selected = st.selectbox(
            "Engagement",
            [
                e["engagement_id"]
                for e in engagements
            ]
        )

        if st.button(
            "Generate Report"
        ):

            try:

                report_path = generate_report(
                    selected
                )

                st.success(
                    f"Report generated: {report_path}"
                )

                st.download_button(
                    "Download Report",
                    data=report_path.read_text(
                        encoding="utf-8"
                    ),
                    file_name=f"{selected}.md",
                    mime="text/markdown"
                )

            except Exception as error:

                st.error(str(error))

    else:

        st.info(
            "No engagements available."
        )


elif page == "Audit":

    st.header("Audit Logs")

    events = read_events()

    if events:

        for event in reversed(events):

            with st.expander(
                f"{event['timestamp']} | "
                f"{event['event']}"
            ):

                st.json(event)

    else:

        st.info(
            "No audit events recorded."
        )

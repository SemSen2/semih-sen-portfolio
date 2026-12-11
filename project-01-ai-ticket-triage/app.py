
import sqlite3

from collections import Counter
from uuid import uuid4

import streamlit as st
from pydantic import ValidationError

from src.models import SupportTicket, TicketChannel, TicketCategory
from src.pipeline import process_ticket, DuplicateTicketError
from src.classifier import ClassificationError
from src.database import initialize_database, list_tickets, get_ticket


st.set_page_config(
    page_title="AI Support Ticket Triage",
    page_icon="🎫",
    layout="wide",
)

st.title("AI Support Ticket Triage")
st.caption("AI-powered classification. Rule-based decisions.")

st.info("Portfolio demo — use fictional customer data only.")

initialize_database()

submit_tab, dashboard_tab = st.tabs([
    "Submit ticket",
    "Support dashboard",
])


# TAB 1: TICKET SUBMISSION

with submit_tab:

    st.header("Submit a support ticket")

    with st.form("ticket_form"):

        subject = st.text_input("Subject", max_chars=200)

        message = st.text_area(
            "Customer message",
            height=150,
        )

        channel = st.selectbox(
            "Channel",
            options=[c.value for c in TicketChannel],
        )

        submitted = st.form_submit_button(
            "Analyze ticket",
            type="primary",
        )

    if submitted:

        st.session_state["last_ticket_id"] = None

        try:
            ticket = SupportTicket(
                ticket_id=str(uuid4()),
                subject=subject or None,
                message=message,
                channel=channel,
            )

            with st.spinner("Analyzing support ticket..."):
                process_ticket(ticket)

            st.session_state["last_ticket_id"] = ticket.ticket_id

        except ValidationError:
            st.error("Please provide a valid support ticket.")

        except (ClassificationError, DuplicateTicketError) as error:
            st.error(str(error))

        except sqlite3.Error:
            st.error("A database error occurred.")

    last_ticket_id = st.session_state.get("last_ticket_id")

    if last_ticket_id:

        result = get_ticket(last_ticket_id)

        if result:

            st.success("Ticket processed successfully!")

            col1, col2, col3 = st.columns(3)

            col1.markdown("**Categories**")
            col1.write(", ".join(result["categories"]))

            col2.metric(
                "Priority",
                result["priority"].title(),
            )

            col3.metric(
                "Human review",
                "Required" if result["requires_human_review"] else "No",
            )

            st.subheader("Summary")
            st.text(result["summary"])

            st.subheader("Decision reason")
            st.text(result["reason"])

            st.subheader("Missing information")

            if result["missing_information"]:
                for item in result["missing_information"]:
                    st.text(f"• {item}")
            else:
                st.write("No missing information identified.")


# TAB 2: SUPPORT DASHBOARD

with dashboard_tab:

    st.header("Support dashboard")

    tickets = list_tickets()

    # Key performance indicators

    total = len(tickets)

    critical = sum(
        t["priority"] == "critical"
        for t in tickets
    )

    high = sum(
        t["priority"] == "high"
        for t in tickets
    )

    review = sum(
        t["requires_human_review"]
        for t in tickets
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total tickets", total)
    col2.metric("Critical tickets", critical)
    col3.metric("High priority", high)
    col4.metric("Human review required", review)

    st.divider()

    # Category distribution

    st.subheader("Tickets by category")

    category_counts = Counter(
        category
        for ticket in tickets
        for category in set(ticket["categories"])
    )

    if category_counts:

        st.bar_chart(
            {
                "Category": list(category_counts.keys()),
                "Tickets": list(category_counts.values()),
            },
            x="Category",
            y="Tickets",
        )

        st.caption(
            "One ticket may belong to multiple categories."
        )

    else:
        st.info("No ticket data available.")

    st.divider()

    # Ticket filters

    st.subheader("Ticket overview")

    filter_col1, filter_col2 = st.columns(2)

    priority_filter = filter_col1.selectbox(
        "Priority",
        ["All", "critical", "high", "medium", "low"],
    )

    category_filter = filter_col2.selectbox(
        "Category",
        ["All"] + [c.value for c in TicketCategory],
    )

    review_only = st.checkbox(
        "Only tickets requiring human review"
    )

    filtered_tickets = []

    for ticket in tickets:

        if (
            priority_filter != "All"
            and ticket["priority"] != priority_filter
        ):
            continue

        if (
            category_filter != "All"
            and category_filter not in ticket["categories"]
        ):
            continue

        if review_only and not ticket["requires_human_review"]:
            continue

        filtered_tickets.append(ticket)

    st.caption(
        f"Showing {len(filtered_tickets)} of {total} tickets"
    )

    display_tickets = [
        {
            "Subject": ticket["subject"],
            "Categories": ", ".join(ticket["categories"]),
            "Priority": ticket["priority"].title(),
            "Human review": ticket["requires_human_review"],
            "Sentiment": ticket["sentiment"].title(),
            "Summary": ticket["summary"],
            "Created at": ticket["created_at"],
            "Ticket ID": ticket["ticket_id"],
        }
        for ticket in filtered_tickets
    ]

    if display_tickets:
        st.dataframe(display_tickets, hide_index=True)
    else:
        st.info("No tickets match the selected filters.")

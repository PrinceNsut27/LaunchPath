"""Stage 3: Interactive 9-Block Business Model Canvas Streamlit view."""

from typing import Any

import streamlit as st

from api_client import APIClientError
from components.badges import render_evidence_badge, render_synthetic_demo_banner
from state import get_client

EVIDENCE_STATUS_OPTIONS = ["verified", "partially_validated", "assumption", "unverified"]
EVIDENCE_SOURCE_OPTIONS = [
    "founder_assumption",
    "customer_interview",
    "external_research",
    "experiment_result",
]

CANVAS_BLOCKS: list[tuple[str, str, str]] = [
    ("customer_segments", "1. Customer Segments", "Who are you creating value for?"),
    ("value_proposition", "2. Value Propositions", "What core problem do you solve?"),
    ("channels", "3. Channels", "How do you reach and deliver to customers?"),
    ("customer_relationships", "4. Customer Relationships", "How do you acquire, retain, and support users?"),
    ("revenue_streams", "5. Revenue Streams", "How and how much will customers pay?"),
    ("key_resources", "6. Key Resources", "What essential assets do you need?"),
    ("key_activities", "7. Key Activities", "What critical work must you execute?"),
    ("key_partners", "8. Key Partnerships", "Who helps you deliver or distribute?"),
    ("cost_structure", "9. Cost Structure", "What are your main fixed and variable costs?"),
]


def _fmt(val: str) -> str:
    return val.replace("_", " ").title()


def render_canvas_module(venture: dict[str, Any]) -> None:
    """Interactive 9-block Business Model Canvas with full add/edit/delete & assumption filter."""
    render_synthetic_demo_banner(venture)
    venture_id = venture["id"]
    client = get_client()

    st.title("Stage 3: Business Model Canvas")
    st.caption("Edit and save all 9 building blocks. Tag every entry with its evidence status to spot unvalidated assumptions.")

    items = client.list_canvas_items(venture_id)
    summary = client.get_canvas_summary(venture_id)

    # Top Completeness Strip
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Blocks Completed", f"{summary['filled_blocks']} / {summary['total_blocks']}")
    m2.metric("Completeness", f"{summary['completeness_pct']}%")
    m3.metric("Total Canvas Entries", summary["total_items"])
    m4.metric("Unvalidated Assumptions", summary["unvalidated_items"])
    st.progress(min(max(summary["completeness_pct"] / 100.0, 0.0), 1.0))

    only_unvalidated = st.toggle(
        "Highlight Unvalidated Assumptions Only (`assumption` / `unverified`)",
        value=False,
    )

    # Group items by block
    by_block: dict[str, list[dict[str, Any]]] = {b[0]: [] for b in CANVAS_BLOCKS}
    for item in items:
        if only_unvalidated and item["evidence_status"] not in ("assumption", "unverified"):
            continue
        if item["block"] in by_block:
            by_block[item["block"]].append(item)

    # Render clean 3x3 interactive grid
    for row_start in range(0, 9, 3):
        cols = st.columns(3)
        for offset in range(3):
            block_key, block_title, block_hint = CANVAS_BLOCKS[row_start + offset]
            with cols[offset]:
                with st.container(border=True):
                    st.markdown(f"#### {block_title}")
                    st.caption(block_hint)

                    block_items = by_block[block_key]
                    if not block_items:
                        st.caption("_No entries yet._")
                    for item in block_items:
                        with st.container(border=True):
                            st.write(item["content"])
                            render_evidence_badge(item["evidence_source"], item["evidence_status"])
                            if item.get("evidence_note"):
                                st.caption(f"Note: {item['evidence_note']}")

                            with st.expander("Edit / Delete", expanded=False):
                                with st.form(f"edit_canvas_{item['id']}"):
                                    e_content = st.text_area(
                                        "Entry text", value=item["content"], height=70
                                    )
                                    e_status = st.selectbox(
                                        "Evidence status",
                                        options=EVIDENCE_STATUS_OPTIONS,
                                        index=EVIDENCE_STATUS_OPTIONS.index(item["evidence_status"]),
                                        format_func=_fmt,
                                    )
                                    cur_src = item["evidence_source"]
                                    if cur_src not in EVIDENCE_SOURCE_OPTIONS:
                                        cur_src = "founder_assumption"
                                    e_source = st.selectbox(
                                        "Source",
                                        options=EVIDENCE_SOURCE_OPTIONS,
                                        index=EVIDENCE_SOURCE_OPTIONS.index(cur_src),
                                        format_func=_fmt,
                                    )
                                    e_note = st.text_input(
                                        "Note / Source", value=item.get("evidence_note") or ""
                                    )
                                    save_btn = st.form_submit_button("Save", type="primary")
                                if save_btn:
                                    try:
                                        client.update_canvas_item(
                                            venture_id,
                                            item["id"],
                                            {
                                                "content": e_content.strip(),
                                                "evidence_status": e_status,
                                                "evidence_source": e_source,
                                                "evidence_note": e_note.strip() or None,
                                            },
                                        )
                                        st.rerun()
                                    except APIClientError as exc:
                                        st.error(exc.message)
                                if st.button(
                                    "Delete Entry",
                                    key=f"del_canvas_{item['id']}",
                                    use_container_width=True,
                                ):
                                    client.delete_canvas_item(venture_id, item["id"])
                                    st.rerun()

                    with st.expander(f"+ Add to {block_title.split('. ', 1)[1]}", expanded=False):
                        with st.form(f"add_canvas_{block_key}"):
                            new_content = st.text_area("Content", height=70)
                            new_status = st.selectbox(
                                "Evidence status",
                                options=EVIDENCE_STATUS_OPTIONS,
                                index=2,
                                format_func=_fmt,
                            )
                            new_source = st.selectbox(
                                "Evidence source",
                                options=EVIDENCE_SOURCE_OPTIONS,
                                index=0,
                                format_func=_fmt,
                            )
                            new_note = st.text_input("Source / Note (optional)")
                            added = st.form_submit_button("Add Entry", type="primary")
                        if added:
                            if len(new_content.strip()) < 3:
                                st.error("Entry must be at least 3 characters.")
                            else:
                                try:
                                    client.create_canvas_item(
                                        venture_id,
                                        {
                                            "block": block_key,
                                            "content": new_content.strip(),
                                            "evidence_status": new_status,
                                            "evidence_source": new_source,
                                            "evidence_note": new_note.strip() or None,
                                        },
                                    )
                                    st.rerun()
                                except APIClientError as exc:
                                    st.error(exc.message)

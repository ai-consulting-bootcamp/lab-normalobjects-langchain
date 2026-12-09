import streamlit as st

from normalobjects_extended import handle_complaint, tracker

st.set_page_config(page_title="NormalObjects Complaint Bureau", layout="centered")

st.title("NormalObjects Complaint Bureau")
st.caption("Chaos Mode investigation UI backed by your extended LangChain agent and memory.")

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("Diagnostics & Controls")

    backend = st.radio(
        "Investigation Backend",
        options=[
            "Lab 1: LangChain Extended (Active)",
            "Lab 2: LangGraph Workflow (Coming Soon)",
        ],
        index=0,
    )
    if backend != "Lab 1: LangChain Extended (Active)":
        st.info("LangGraph backend is planned for Lab 2. Using LangChain Extended for now.")

    if st.button("Clear History & Reset Stats", use_container_width=True):
        st.session_state.history = []
        for k in tracker.usage_count:
            tracker.usage_count[k] = 0
        tracker.tool_sequences.clear()
        tracker.runs.clear()
        st.rerun()

    st.divider()
    st.subheader("Cumulative Tool Usage")
    stats = tracker.get_statistics()
    total_time = sum(r.get("elapsed_sec", 0.0) for r in stats["runs"])

    col1, col2 = st.columns(2)
    col1.metric("Total Tool Calls", stats["total_tool_calls"])
    col2.metric("Total Time", f"{total_time:.2f}s")
    st.caption(f"Most used tool: **{stats['most_used'] or 'None yet'}**")

    for tool_name, count in stats["tool_counts"].items():
        st.write(f"- `{tool_name}`: **{count}**")

thread_id = st.text_input("Session ID (conversation memory thread)", value="streamlit-session-1")
complaint = st.text_area(
    "Upside Down Complaint",
    placeholder="Ask about demogorgons, portal schedules, psychic strain, or earlier complaints...",
    height=100,
)

if st.button("Investigate Complaint", type="primary"):
    if not complaint.strip():
        st.warning("Enter a complaint before submitting.")
    else:
        with st.spinner("Consulting the Upside Down..."):
            reply = handle_complaint(
                complaint.strip(),
                thread_id=thread_id.strip() or "streamlit-session-1",
            )
            last_run = tracker.runs[-1] if tracker.runs else {}

        st.session_state.history.append({
            "complaint": complaint.strip(),
            "reply": reply,
            "sequence": last_run.get("sequence", []),
            "elapsed_sec": last_run.get("elapsed_sec", 0.0),
        })
        st.rerun()

for item in reversed(st.session_state.history):
    st.divider()
    st.subheader(f"Complaint: {item['complaint']}")
    st.markdown(item["reply"])
    seq_label = " -> ".join(item["sequence"]) if item["sequence"] else "none (used memory/context)"
    st.caption(f"Tools ({len(item['sequence'])}): {seq_label} | Time: {item['elapsed_sec']}s")
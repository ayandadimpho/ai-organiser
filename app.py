from datetime import date, timedelta

import streamlit as st

from parser import parse_notes
from planner import plan_day
from db import init_db, save_note, get_tasks, set_status

st.set_page_config(page_title="AI Organiser", page_icon="📝")
init_db()
st.title("📝 AI Organiser")

PRIORITY_ICON = {"high": "🔴", "medium": "🟠", "low": "🟢"}


def toggle(task_id, key):
    new_status = "done" if st.session_state[key] else "todo"
    set_status(task_id, new_status)


tab_add, tab_tasks, tab_plan = st.tabs(["Add notes", "My tasks", "Plan my day"])

with tab_add:
    notes = st.text_area("Paste your notes", height=250)
    if st.button("Process notes", type="primary"):
        if not notes.strip():
            st.warning("Paste some notes first.")
        else:
            with st.spinner("Reading your notes..."):
                try:
                    result = parse_notes(notes)
                    save_note(notes, result)
                except Exception as e:
                    st.error(f"Something went wrong: {e}")
                else:
                    st.success("Saved! See them in the My tasks tab.")
                    st.subheader("Summary")
                    st.write(result.summary)
                    st.subheader("Action items")
                    if not result.action_items:
                        st.info("No action items found in these notes.")
                    for item in result.action_items:
                        icon = PRIORITY_ICON[item.priority]
                        owner = item.owner or "Unassigned"
                        due = item.due_date or "No date"
                        st.write(f"{icon} {item.task} — {owner} · {due}")

with tab_tasks:
    view = st.radio(
        "Show",
        ["Open", "Overdue", "Due this week", "Done"],
        horizontal=True,
    )
    today = date.today()
    week = (today + timedelta(days=7)).isoformat()
    today = today.isoformat()

    tasks = get_tasks()
    if view == "Open":
        shown = [t for t in tasks if t["status"] == "todo"]
    elif view == "Overdue":
        shown = [t for t in tasks if t["status"] == "todo"
                 and t["due_date"] and t["due_date"] < today]
    elif view == "Due this week":
        shown = [t for t in tasks if t["status"] == "todo"
                 and t["due_date"] and today <= t["due_date"] <= week]
    else:
        shown = [t for t in tasks if t["status"] == "done"]

    if not shown:
        st.info("Nothing here.")
    for t in shown:
        icon = PRIORITY_ICON[t["priority"]]
        owner = t["owner"] or "Unassigned"
        due = t["due_date"] or "No date"
        st.write(f"{icon} **{t['task']}**  \n{owner} · {due}")
        if t["status"] == "todo":
            if st.button("✅ Mark done", key=f"done_{t['id']}"):
                set_status(t["id"], "done")
                st.rerun()
        else:
            if st.button("↩ Reopen", key=f"reopen_{t['id']}"):
                set_status(t["id"], "todo")
                st.rerun()
        st.divider()

with tab_plan:
    st.write("Let the AI pick what to focus on today.")
    if st.button("Plan my day", type="primary"):
        open_tasks = [t for t in get_tasks() if t["status"] == "todo"]
        if not open_tasks:
            st.info("No open tasks. Add some notes first.")
        else:
            with st.spinner("Planning..."):
                try:
                    plan = plan_day(open_tasks)
                except Exception as e:
                    st.error(f"Something went wrong: {e}")
                else:
                    st.subheader(plan.headline)
                    by_id = {t["id"]: t for t in open_tasks}
                    n = 0
                    for item in plan.plan:
                        t = by_id.get(item.task_id)
                        if not t:
                            continue
                        n += 1
                        st.write(f"**{n}. {t['task']}**  \n{item.reason}")

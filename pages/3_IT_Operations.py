import streamlit as st
import pandas as pd
import datetime
from app.data.tickets import get_all_tickets, insert_ticket, update_ticket_status, delete_ticket
from openai import OpenAI

st.set_page_config(page_title="IT Operations", layout="wide")

if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.error("Please login first.")
    st.stop()

st.title("IT Operations Dashboard")

# FETCH DATA 
df_tickets = get_all_tickets()


st.subheader("Ticket Metrics")

if not df_tickets.empty:
    # 1. Metrics
    total = len(df_tickets)
    high = len(df_tickets[df_tickets['priority'] == 'High'])
    open_t = len(df_tickets[df_tickets['status'] == 'Open'])

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Tickets", total)
    col2.metric("High Priority", high)
    col3.metric("Open Tickets", open_t)

    # 2. Single Chart: Status Distribution
    st.subheader("Current Ticket Status")
    status_counts = df_tickets['status'].value_counts()
    st.bar_chart(status_counts)

else:
    st.info("No tickets found.")

#CRUD Operations
st.divider()
st.header("Ticket Management")

tab_view, tab_add, tab_update, tab_delete = st.tabs([
    "View Queue", "Create Ticket", "Update Status", "Delete"
])

# --- READ ---
with tab_view:
    st.dataframe(df_tickets, use_container_width=True)

# --- CREATE ---
with tab_add:
    with st.form("add_tick"):
        tid = st.text_input("Ticket ID (e.g. T-100)")
        subj = st.text_input("Subject")
        prio = st.selectbox("Priority", ["Low", "Medium", "High"])
        cat = st.selectbox("Category", ["Hardware", "Software", "Network"])
        desc = st.text_area("Description")
        
        if st.form_submit_button("Submit"):
            today = str(datetime.date.today())
            insert_ticket(tid, prio, "Open", cat, subj, desc, today, None, None)
            st.success("Created!")
            st.rerun()

# --- UPDATE ---
with tab_update:
    if not df_tickets.empty:
        opts = {f"{row['ticket_id']} (ID: {row['id']})": row['id'] for i, row in df_tickets.iterrows()}
        sel_lbl = st.selectbox("Select Ticket", list(opts.keys()))
        sel_id = opts[sel_lbl]
        new_stat = st.selectbox("New Status", ["Open", "In Progress", "Resolved", "Closed"])
        
        if st.button("Update Status"):
            update_ticket_status(sel_id, new_stat)
            st.success("Updated!")
            st.rerun()

# --- DELETE ---
with tab_delete:
    if not df_tickets.empty:
        ids = df_tickets['id'].tolist()
        del_id = st.selectbox("Select ID to Delete", ids)
        if st.button("Confirm Delete", type="primary"):
            delete_ticket(del_id)
            st.success("Deleted.")
            st.rerun()



client=OpenAI(api_key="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")

with st.sidebar:
    st.title("💬 Chat Controls")
    message_count = len(st.session_state.get("messages", [])) - 1
    st.metric("Messages", message_count)
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = [
        {"role": "system", "content": "You are a IT expert."}
        ]
        st.rerun()

if"messages"not in st.session_state:
    st.session_state.messages =[{"role":"system","content":"You are a IT expert."}]

for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.write(message["content"])


user_input = st.chat_input("Type your message")

if user_input:
    with st.chat_message("user"):
        st.write(user_input)
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=st.session_state.messages,
        stream=True
    )
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
    
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            message_placeholder.markdown(full_response + "▌")
    
    message_placeholder.markdown(full_response)

    

    st.session_state.messages.append(
        {"role": "assistant", "content": full_response}
    )
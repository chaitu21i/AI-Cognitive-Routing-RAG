# app.py (CHAT VERSION)

import streamlit as st
from router import route_post_to_bots, personas
from langraph_flow import build_graph
from rag import generate_defense_reply

st.set_page_config(page_title="AI Chat System", layout="wide")

st.title("🤖 AI Multi-Agent Chat System")

# -----------------------------
# 💬 Chat History
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# 💬 Display Chat
# -----------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# -----------------------------
# 🧠 USER INPUT
# -----------------------------
user_input = st.chat_input("Ask anything...")

if user_input:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    # -----------------------------
    # 🧠 PHASE 1: Routing
    # -----------------------------
    bots = route_post_to_bots(user_input)

    if not bots:
        bots = ["bot_a"]  # fallback

    # -----------------------------
    # 🤖 PHASE 2: Generate Response
    # -----------------------------
    graph = build_graph()

    responses = []

    for bot in bots:
        result = graph.invoke({
            "bot_id": bot,
            "persona": personas[bot]
        })

        responses.append(result["post_content"])

    # Combine responses
    final_response = " ".join(responses)

    # -----------------------------
    # 🔥 PHASE 3: Defense / Context
    # -----------------------------
    history_text = " ".join([m["content"] for m in st.session_state.messages])

    safe_response = generate_defense_reply(
        bots[0],
        user_input,
        history_text,
        final_response
    )

    # Show AI response
    with st.chat_message("assistant"):
        st.write(safe_response)

    st.session_state.messages.append({
        "role": "assistant",
        "content": safe_response
    })
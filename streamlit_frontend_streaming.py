import streamlit as st
import requests
import json
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage

CONFIG = {"configurable": {"thread_id": "thread-1"}}

# Initialize chat history
if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

# -----------------------------------------
# TOKEN STREAMING FUNCTION (Ollama native)
# -----------------------------------------
def stream_ollama(prompt):
    url = "http://localhost:11434/api/chat"
    payload = {
        "model": "phi3:mini",
        "messages": [{"role": "user", "content": prompt}],
        "stream": True
    }

    response = requests.post(url, json=payload, stream=True)

    for line in response.iter_lines():
        if line:
            obj = json.loads(line.decode())
            token = obj["message"]["content"]
            yield token


# -----------------------------------------
# CHAT UI
# -----------------------------------------
st.title("🚀 Streaming Chatbot")

# Show previous messages
for msg in st.session_state["message_history"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# User input box
user_input = st.chat_input("Type here...")

if user_input:

    # Add user message to history
    st.session_state["message_history"].append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.write(user_input)

    # Save user message to LangGraph memory
    chatbot.invoke(
        {"messages": [HumanMessage(content=user_input)]},
        config=CONFIG
    )

    # -----------------------------------------
    # STREAM ASSISTANT RESPONSE
    # -----------------------------------------
    with st.chat_message("assistant"):

        # Use a mutable list so closure can modify it
        full_reply = [""]

        def generate_stream():
            for token in stream_ollama(user_input):
                full_reply[0] += token     # Append streamed token
                yield token                # Show streaming output

        # Stream to UI
        st.write_stream(generate_stream())

    # Save final full reply to chat history
    st.session_state["message_history"].append({
        "role": "assistant",
        "content": full_reply[0]
    })

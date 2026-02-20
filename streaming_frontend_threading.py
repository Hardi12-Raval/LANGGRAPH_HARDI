# # streaming_frontend_threading.py
# import streamlit as st
# import requests
# import json
# import uuid
# from typing import List, Dict

# from langgraph_backend import chatbot
# from langchain_core.messages import HumanMessage

# # -----------------------------
# # Helpers: thread id + conversation load/save
# # -----------------------------
# def generate_thread_id() -> str:
#     return str(uuid.uuid4())

# def add_thread(thread_id: str):
#     if thread_id not in st.session_state["chat_threads"]:
#         st.session_state["chat_threads"].append(thread_id)

# def reset_chat():
#     new_id = generate_thread_id()
#     st.session_state["message_history"] = []
#     st.session_state["thread_id"] = new_id
#     add_thread(new_id)
#     st.rerun()


# def load_conversation(thread_id: str) -> List[Dict]:
#     """Return list of messages as dicts: {'role': 'user'|'assistant', 'content': str}"""
#     state = chatbot.get_state(config={"configurable": {"thread_id": thread_id}}).values
#     msgs = state.get("messages", [])
#     out = []
#     for m in msgs:
#         # langchain message classes: HumanMessage, AIMessage, etc.
#         # HumanMessage check
#         try:
#             from langchain_core.messages import HumanMessage as _HM
#             if isinstance(m, _HM):
#                 out.append({"role": "user", "content": m.content})
#             else:
#                 # fallback: treat as assistant/AIMessage
#                 out.append({"role": "assistant", "content": getattr(m, "content", str(m))})
#         except Exception:
#             out.append({"role": "assistant", "content": getattr(m, "content", str(m))})
#     return out

# # -----------------------------
# # Init session state
# # -----------------------------
# if "message_history" not in st.session_state:
#     st.session_state["message_history"] = []

# if "thread_id" not in st.session_state:
#     st.session_state["thread_id"] = generate_thread_id()

# if "chat_threads" not in st.session_state:
#     st.session_state["chat_threads"] = []
# add_thread(st.session_state["thread_id"])

# # config object used when calling LangGraph checkpointer
# def get_config():
#     return {"configurable": {"thread_id": st.session_state["thread_id"]}}

# # -----------------------------
# # Streaming: Ollama native API (token-by-token)
# # -----------------------------
# def stream_ollama(messages: List[Dict]):
#     """
#     messages: list of dicts like [{"role":"user","content":"..."}, {"role":"assistant","content":"..."}]
#     """
#     url = "http://localhost:11434/api/chat"
#     payload = {
#         "model": "llama3.1",  # change if you want
#         "messages": messages,
#         "stream": True
#     }

#     resp = requests.post(url, json=payload, stream=True, timeout=60)
#     for line in resp.iter_lines():
#         if not line:
#             continue
#         try:
#             data = json.loads(line.decode())
#         except Exception:
#             continue
#         # different Ollama versions may structure frames differently; prefer message.content
#         token = None
#         if isinstance(data, dict):
#             # common structure: {"message": {"role":"assistant","content":"..."}, ...}
#             if "message" in data and isinstance(data["message"], dict):
#                 token = data["message"].get("content")
#             # some frames may include "token" or "delta"
#             token = token or data.get("token") or data.get("delta")
#         if token:
#             yield token

# # -----------------------------
# # Sidebar (threads)
# # -----------------------------
# st.sidebar.title("LangGraph Chatbot")
# if st.sidebar.button("🆕 New Chat"):
#     reset_chat()

# st.sidebar.header("Conversations")
# # allow selecting an existing thread
# sel = st.sidebar.selectbox("Select thread", st.session_state["chat_threads"], index=st.session_state["chat_threads"].index(st.session_state["thread_id"]))
# if sel and sel != st.session_state["thread_id"]:
#     st.session_state["thread_id"] = sel
#     # load messages from LangGraph checkpointer
#     loaded = load_conversation(sel)
#     st.session_state["message_history"] = loaded

# st.sidebar.caption(f"Active thread: {st.session_state['thread_id']}")

# # -----------------------------
# # Main UI
# # -----------------------------
# st.title("🚀 Streaming Chatbot (LangGraph + Ollama)")

# # display history
# for msg in st.session_state["message_history"]:
#     with st.chat_message(msg["role"]):
#         st.write(msg["content"])

# # user input
# user_input = st.chat_input("Type here...")

# if user_input:
#     # append to local UI history immediately
#     st.session_state["message_history"].append({"role": "user", "content": user_input})
#     with st.chat_message("user"):
#         st.write(user_input)

#     # persist user message to LangGraph checkpointer so get_state has it
#     chatbot.invoke(
#         {"messages": [HumanMessage(content=user_input)]},
#         config=get_config()
#     )

#     # prepare full conversation in Ollama expected format (list of dicts)
#     # Use the session history (which includes user messages and assistant replies saved locally)
#     ollama_messages = []
#     for m in st.session_state["message_history"]:
#         # Ollama expects "role": "user" or "assistant"
#         ollama_messages.append({"role": m["role"], "content": m["content"]})

#     # stream assistant reply (full context)
#     with st.chat_message("assistant"):
#         full = [""]  # mutable container for closure
#         def gen():
#             for token in stream_ollama(ollama_messages):
#                 full[0] += token
#                 yield token
#         st.write_stream(gen())

#     # save assistant reply locally AND (optionally) into LangGraph memory
#     st.session_state["message_history"].append({"role": "assistant", "content": full[0]})
#     # persist the assistant reply to LangGraph so subsequent get_state returns it
#     # Note: LangGraph expects BaseMessage objects; we can call invoke with human/ai messages,
#     # but easiest is to call chatbot.invoke with the assistant message as a plain BaseMessage via model output.
#     # Simpler approach: call chatbot.invoke passing the full AI reply as a HumanMessage to append (works if your graph reducer expects BaseMessage).
#     # We'll append via calling invoke with a HumanMessage (role doesn't matter for storage structure in many setups).
#     chatbot.invoke(
#         {"messages": [HumanMessage(content=full[0])]},
#         config=get_config()
#     )


# streaming_frontend_threading.py
import streamlit as st
import requests
import json
import uuid
from typing import List, Dict

from langgraph_tool_backend import chatbot
from langchain_core.messages import HumanMessage


# ---------------------------------------------
# Generate thread ID + Name
# ---------------------------------------------
def generate_thread_id():
    return str(uuid.uuid4())

def create_conversation_name(first_message: str):
    """Generate a human-readable conversation name from the user's message."""
    if len(first_message) > 30:
        first_message = first_message[:30] + "..."
    return first_message.strip().capitalize()


# ---------------------------------------------
# Load conversation from LangGraph memory
# ---------------------------------------------
def load_conversation(thread_id: str) -> List[Dict]:
    state = chatbot.get_state(
        config={"configurable": {"thread_id": thread_id}}
    ).values

    msgs = state.get("messages", [])
    output = []

    from langchain_core.messages import HumanMessage, AIMessage

    for m in msgs:
        if isinstance(m, HumanMessage):
            output.append({"role": "user", "content": m.content})
        else:
            output.append({"role": "assistant", "content": m.content})

    return output


# ---------------------------------------------
# Init session state
# ---------------------------------------------
if "conversations" not in st.session_state:
    st.session_state["conversations"] = []   # list of {id, name}

if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = generate_thread_id()

if "message_history" not in st.session_state:
    st.session_state["message_history"] = []


# -----------------------------------------
# Utility functions
# -----------------------------------------
def generate_thread_id():
    import uuid
    return str(uuid.uuid4())

def add_thread(thread_id):
    if "conversations" not in st.session_state:
        st.session_state["conversations"] = []

    if thread_id not in [c["id"] for c in st.session_state["conversations"]]:
        st.session_state["conversations"].append({
            "id": thread_id,
            "name": f"Conversation {len(st.session_state['conversations']) + 1}"
        })

def reset_chat():
    """Create a new empty chat thread."""
    new_id = generate_thread_id()

    # update session
    st.session_state["thread_id"] = new_id
    st.session_state["message_history"] = []

    # register new conversation
    add_thread(new_id)

    # force Streamlit to refresh UI
    st.rerun()


# Utility: get current conversation config
def get_config():
    return {"configurable": {"thread_id": st.session_state["thread_id"]}}


# ---------------------------------------------
# Streaming from Ollama (token-by-token)
# ---------------------------------------------
def stream_ollama(messages: List[Dict]):
    payload = {
        "model": "llama3.1",
        "messages": messages,
        "stream": True
    }

    resp = requests.post(
        "http://localhost:11434/api/chat",
        json=payload,
        stream=True
    )

    for line in resp.iter_lines():
        if not line:
            continue
        data = json.loads(line.decode())

        token = None
        if "message" in data:
            token = data["message"].get("content")

        if token:
            yield token


# ---------------------------------------------
# Sidebar UI
# ---------------------------------------------
# -----------------------------
# Sidebar (threads)
# -----------------------------
st.sidebar.title("LangGraph Chatbot")

if st.sidebar.button("🆕 New Chat"):
    reset_chat()

st.sidebar.subheader("Conversations")

conversation_labels = [
    f"{c['name']} ({c['id'][:6]})"
    for c in st.session_state["conversations"]
]
conversation_ids = [c["id"] for c in st.session_state["conversations"]]

# If there are no conversations yet → create the first automatically
if not conversation_ids:
    new_id = generate_thread_id()
    st.session_state["conversations"].append({
        "id": new_id,
        "name": "Conversation 1"
    })
    conversation_ids = [new_id]
    conversation_labels = [f"Conversation 1 ({new_id[:6]})"]
    st.session_state["thread_id"] = new_id

# Find index safely
try:
    default_index = conversation_ids.index(st.session_state["thread_id"])
except ValueError:
    # thread_id not in list → reset
    st.session_state["thread_id"] = conversation_ids[0]
    default_index = 0

# Selectbox safe version
selected_label = st.sidebar.selectbox(
    "Select thread",
    conversation_labels,
    index=default_index
)

# If user picks something
if selected_label:
    selected_index = conversation_labels.index(selected_label)
    selected_thread_id = conversation_ids[selected_index]

    # Switch thread if needed
    if selected_thread_id != st.session_state["thread_id"]:
        st.session_state["thread_id"] = selected_thread_id
        st.session_state["message_history"] = load_conversation(selected_thread_id)
        st.rerun()

st.sidebar.caption(f"Active thread: {st.session_state['thread_id']}")



# ---------------------------------------------
# MAIN UI
# ---------------------------------------------
st.title("🚀 Streaming Chatbot")

# Display full conversation history
for msg in st.session_state["message_history"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Chat input
user_input = st.chat_input("Type here...")

if user_input:

    # If this is the first message of a NEW conversation → rename appropriately
    if len(st.session_state["message_history"]) == 0:
        # Update name based on first message
        name = create_conversation_name(user_input)
        for c in st.session_state["conversations"]:
            if c["id"] == st.session_state["thread_id"]:
                c["name"] = name

    # Save user message to UI
    st.session_state["message_history"].append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.write(user_input)

    # Save inside LangGraph memory
    chatbot.invoke(
        {"messages": [HumanMessage(content=user_input)]},
        config=get_config()
    )

    # Build full history for Ollama
    ollama_msgs = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state["message_history"]
    ]

    # STREAM THE ASSISTANT REPLY
    with st.chat_message("assistant"):
        full = [""]

        def stream_gen():
            for token in stream_ollama(ollama_msgs):
                full[0] += token
                yield token

        st.write_stream(stream_gen())

    # Save to UI
    st.session_state["message_history"].append({
        "role": "assistant",
        "content": full[0]
    })

    # Save to LangGraph memory
    chatbot.invoke(
        {"messages": [HumanMessage(content=full[0])]},
        config=get_config()
    )

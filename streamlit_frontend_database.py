# # # streaming_frontend_threading.py
# # import streamlit as st
# # import requests
# # import json
# # import uuid
# # from typing import List, Dict

# # from langgraph_backend import chatbot
# # from langchain_core.messages import HumanMessage

# # # -----------------------------
# # # Helpers: thread id + conversation load/save
# # # -----------------------------
# # def generate_thread_id() -> str:
# #     return str(uuid.uuid4())

# # def add_thread(thread_id: str):
# #     if thread_id not in st.session_state["chat_threads"]:
# #         st.session_state["chat_threads"].append(thread_id)

# # def reset_chat():
# #     new_id = generate_thread_id()
# #     st.session_state["message_history"] = []
# #     st.session_state["thread_id"] = new_id
# #     add_thread(new_id)
# #     st.rerun()


# # def load_conversation(thread_id: str) -> List[Dict]:
# #     """Return list of messages as dicts: {'role': 'user'|'assistant', 'content': str}"""
# #     state = chatbot.get_state(config={"configurable": {"thread_id": thread_id}}).values
# #     msgs = state.get("messages", [])
# #     out = []
# #     for m in msgs:
# #         # langchain message classes: HumanMessage, AIMessage, etc.
# #         # HumanMessage check
# #         try:
# #             from langchain_core.messages import HumanMessage as _HM
# #             if isinstance(m, _HM):
# #                 out.append({"role": "user", "content": m.content})
# #             else:
# #                 # fallback: treat as assistant/AIMessage
# #                 out.append({"role": "assistant", "content": getattr(m, "content", str(m))})
# #         except Exception:
# #             out.append({"role": "assistant", "content": getattr(m, "content", str(m))})
# #     return out

# # # -----------------------------
# # # Init session state
# # # -----------------------------
# # if "message_history" not in st.session_state:
# #     st.session_state["message_history"] = []

# # if "thread_id" not in st.session_state:
# #     st.session_state["thread_id"] = generate_thread_id()

# # if "chat_threads" not in st.session_state:
# #     st.session_state["chat_threads"] = []
# # add_thread(st.session_state["thread_id"])

# # # config object used when calling LangGraph checkpointer
# # def get_config():
# #     return {"configurable": {"thread_id": st.session_state["thread_id"]}}

# # # -----------------------------
# # # Streaming: Ollama native API (token-by-token)
# # # -----------------------------
# # def stream_ollama(messages: List[Dict]):
# #     """
# #     messages: list of dicts like [{"role":"user","content":"..."}, {"role":"assistant","content":"..."}]
# #     """
# #     url = "http://localhost:11434/api/chat"
# #     payload = {
# #         "model": "llama3.1",  # change if you want
# #         "messages": messages,
# #         "stream": True
# #     }

# #     resp = requests.post(url, json=payload, stream=True, timeout=60)
# #     for line in resp.iter_lines():
# #         if not line:
# #             continue
# #         try:
# #             data = json.loads(line.decode())
# #         except Exception:
# #             continue
# #         # different Ollama versions may structure frames differently; prefer message.content
# #         token = None
# #         if isinstance(data, dict):
# #             # common structure: {"message": {"role":"assistant","content":"..."}, ...}
# #             if "message" in data and isinstance(data["message"], dict):
# #                 token = data["message"].get("content")
# #             # some frames may include "token" or "delta"
# #             token = token or data.get("token") or data.get("delta")
# #         if token:
# #             yield token

# # # -----------------------------
# # # Sidebar (threads)
# # # -----------------------------
# # st.sidebar.title("LangGraph Chatbot")
# # if st.sidebar.button("🆕 New Chat"):
# #     reset_chat()

# # st.sidebar.header("Conversations")
# # # allow selecting an existing thread
# # sel = st.sidebar.selectbox("Select thread", st.session_state["chat_threads"], index=st.session_state["chat_threads"].index(st.session_state["thread_id"]))
# # if sel and sel != st.session_state["thread_id"]:
# #     st.session_state["thread_id"] = sel
# #     # load messages from LangGraph checkpointer
# #     loaded = load_conversation(sel)
# #     st.session_state["message_history"] = loaded

# # st.sidebar.caption(f"Active thread: {st.session_state['thread_id']}")

# # # -----------------------------
# # # Main UI
# # # -----------------------------
# # st.title("🚀 Streaming Chatbot (LangGraph + Ollama)")

# # # display history
# # for msg in st.session_state["message_history"]:
# #     with st.chat_message(msg["role"]):
# #         st.write(msg["content"])

# # # user input
# # user_input = st.chat_input("Type here...")

# # if user_input:
# #     # append to local UI history immediately
# #     st.session_state["message_history"].append({"role": "user", "content": user_input})
# #     with st.chat_message("user"):
# #         st.write(user_input)

# #     # persist user message to LangGraph checkpointer so get_state has it
# #     chatbot.invoke(
# #         {"messages": [HumanMessage(content=user_input)]},
# #         config=get_config()
# #     )

# #     # prepare full conversation in Ollama expected format (list of dicts)
# #     # Use the session history (which includes user messages and assistant replies saved locally)
# #     ollama_messages = []
# #     for m in st.session_state["message_history"]:
# #         # Ollama expects "role": "user" or "assistant"
# #         ollama_messages.append({"role": m["role"], "content": m["content"]})

# #     # stream assistant reply (full context)
# #     with st.chat_message("assistant"):
# #         full = [""]  # mutable container for closure
# #         def gen():
# #             for token in stream_ollama(ollama_messages):
# #                 full[0] += token
# #                 yield token
# #         st.write_stream(gen())

# #     # save assistant reply locally AND (optionally) into LangGraph memory
# #     st.session_state["message_history"].append({"role": "assistant", "content": full[0]})
# #     # persist the assistant reply to LangGraph so subsequent get_state returns it
# #     # Note: LangGraph expects BaseMessage objects; we can call invoke with human/ai messages,
# #     # but easiest is to call chatbot.invoke with the assistant message as a plain BaseMessage via model output.
# #     # Simpler approach: call chatbot.invoke passing the full AI reply as a HumanMessage to append (works if your graph reducer expects BaseMessage).
# #     # We'll append via calling invoke with a HumanMessage (role doesn't matter for storage structure in many setups).
# #     chatbot.invoke(
# #         {"messages": [HumanMessage(content=full[0])]},
# #         config=get_config()
# #     )


# # streaming_frontend_threading.py
# import streamlit as st
# import requests
# import json
# import uuid
# from typing import List, Dict

# from langgraph_database_backend import chatbot, retrieve_all_threads
# from langchain_core.messages import HumanMessage


# # ---------------------------------------------------------
# # Helpers
# # ---------------------------------------------------------
# def generate_thread_id():
#     return str(uuid.uuid4())


# def create_conversation_name(first_message: str):
#     """Generate human-readable title."""
#     first_message = first_message.strip()
#     if len(first_message) > 30:
#         first_message = first_message[:30] + "..."
#     return first_message.capitalize()


# def convert_threads_to_dict(threads):
#     """Convert raw thread IDs → proper conversation dicts."""
#     formatted = []
#     for t in threads:
#         if isinstance(t, str):
#             formatted.append({
#                 "id": t,
#                 "name": f"Conversation {len(formatted) + 1}"
#             })
#         else:
#             formatted.append(t)
#     return formatted


# # ---------------------------------------------------------
# # Initialization for Streamlit Session State
# # ---------------------------------------------------------
# if "conversations" not in st.session_state:
#     raw = retrieve_all_threads()
#     st.session_state["conversations"] = convert_threads_to_dict(raw)

# if "thread_id" not in st.session_state:
#     if len(st.session_state["conversations"]) > 0:
#         st.session_state["thread_id"] = st.session_state["conversations"][0]["id"]
#     else:
#         st.session_state["thread_id"] = generate_thread_id()

# if "message_history" not in st.session_state:
#     st.session_state["message_history"] = []


# # -----------------------------
# # Load conversation from SQLite
# # -----------------------------
# def load_conversation(thread_id: str) -> List[Dict]:
#     state = chatbot.get_state(
#         config={"configurable": {"thread_id": thread_id}}
#     ).values

#     msgs = state.get("messages", [])
#     output = []

#     from langchain_core.messages import HumanMessage, AIMessage

#     for m in msgs:
#         if isinstance(m, HumanMessage):
#             output.append({"role": "user", "content": m.content})
#         else:
#             output.append({"role": "assistant", "content": m.content})

#     return output


# # ---------------------------------------------------------
# # Utility: update LangGraph config
# # ---------------------------------------------------------
# def get_config():
#     return {"configurable": {"thread_id": st.session_state["thread_id"]}}


# # ---------------------------------------------------------
# # Streaming from Ollama — TRUE TOKEN STREAMING
# # ---------------------------------------------------------
# def stream_ollama(messages: List[Dict]):
#     payload = {
#         "model": "llama3.1",
#         "messages": messages,
#         "stream": True
#     }

#     resp = requests.post(
#         "http://localhost:11434/api/chat",
#         json=payload,
#         stream=True,
#         timeout=60
#     )

#     for line in resp.iter_lines():
#         if not line:
#             continue
#         data = json.loads(line.decode())

#         token = None
#         if "message" in data:
#             token = data["message"].get("content")

#         if token:
#             yield token


# # ---------------------------------------------------------
# # Sidebar UI
# # ---------------------------------------------------------
# st.sidebar.title("💬 LangGraph Chatbot")

# # NEW CHAT BUTTON
# if st.sidebar.button("➕ New Chat"):
#     new_id = generate_thread_id()
#     st.session_state["thread_id"] = new_id
#     st.session_state["message_history"] = []

#     st.session_state["conversations"].append({
#         "id": new_id,
#         "name": f"Conversation {len(st.session_state['conversations']) + 1}"
#     })
#     st.rerun()

# # Conversation List
# st.sidebar.subheader("All Conversations")

# conversation_ids = [c["id"] for c in st.session_state["conversations"]]
# conversation_labels = [f"{c['name']} ({c['id'][:6]})" for c in st.session_state["conversations"]]

# # Select active conversation
# try:
#     default_index = conversation_ids.index(st.session_state["thread_id"])
# except ValueError:
#     st.session_state["thread_id"] = conversation_ids[0]
#     default_index = 0

# selected_label = st.sidebar.selectbox(
#     "Select conversation:",
#     conversation_labels,
#     index=default_index
# )

# selected_index = conversation_labels.index(selected_label)
# selected_thread_id = conversation_ids[selected_index]

# # Switch to selected conversation
# if selected_thread_id != st.session_state["thread_id"]:
#     st.session_state["thread_id"] = selected_thread_id
#     st.session_state["message_history"] = load_conversation(selected_thread_id)
#     st.rerun()

# st.sidebar.caption(f"🟢 Active: {st.session_state['thread_id']}")


# # ---------------------------------------------------------
# # MAIN CHAT UI
# # ---------------------------------------------------------
# st.title("🚀 Streaming Chatbot")

# # Display history
# for msg in st.session_state["message_history"]:
#     with st.chat_message(msg["role"]):
#         st.write(msg["content"])

# # User input
# user_input = st.chat_input("Type here...")

# if user_input:

#     # FIRST USER MESSAGE → rename conversation
#     if len(st.session_state["message_history"]) == 0:
#         new_name = create_conversation_name(user_input)
#         for c in st.session_state["conversations"]:
#             if c["id"] == st.session_state["thread_id"]:
#                 c["name"] = new_name

#     # Add user message
#     st.session_state["message_history"].append(
#         {"role": "user", "content": user_input}
#     )

#     with st.chat_message("user"):
#         st.write(user_input)

#     # Save to LangGraph memory
#     chatbot.invoke(
#         {"messages": [HumanMessage(content=user_input)]},
#         config=get_config()
#     )

#     # Build full conversation for Ollama
#     history_for_ollama = [
#         {"role": m["role"], "content": m["content"]}
#         for m in st.session_state["message_history"]
#     ]

#     # STREAM ASSISTANT TOKEN-BY-TOKEN
#     with st.chat_message("assistant"):
#         full_reply = [""]

#         def generate():
#             for token in stream_ollama(history_for_ollama):
#                 full_reply[0] += token
#                 yield token

#         st.write_stream(generate())

#     # Save final assistant reply
#     st.session_state["message_history"].append(
#         {"role": "assistant", "content": full_reply[0]}
#     )

#     # Also store in LangGraph memory
#     chatbot.invoke(
#         {"messages": [HumanMessage(content=full_reply[0])]},
#         config=get_config()
#     )


# import streamlit as st
# import uuid
# import json
# import requests

# from langchain_core.messages import HumanMessage
# from langgraph_tool_backend import chatbot, retrieve_all_threads




# # --------- HELPERS ----------
# def generate_thread():
#     return str(uuid.uuid4())


# def load_thread(thread_id):
#     state = chatbot.get_state({"configurable": {"thread_id": thread_id}}).values
#     msgs = state.get("messages", [])

#     output = []
#     from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

#     for m in msgs:
#         if isinstance(m, HumanMessage):
#             output.append({"role": "user", "content": m.content})
#         else:
#             output.append({"role": "assistant", "content": m.content})
#     return output


# # --------- SESSION STATE INIT ----------
# if "threads" not in st.session_state:
#     st.session_state["threads"] = []

# if "thread_id" not in st.session_state:
#     st.session_state["thread_id"] = generate_thread()

# if "messages" not in st.session_state:
#     st.session_state["messages"] = []


# # --------- ADD THREAD IF NEW ----------
# if st.session_state["thread_id"] not in st.session_state["threads"]:
#     st.session_state["threads"].append(st.session_state["thread_id"])


# # --------- STREAMLLAMA FOR STREAMING ----------
# def stream_ollama(messages):
#     payload = {
#         "model": "llama3.1",
#         "messages": messages,
#         "stream": True
#     }
#     resp = requests.post("http://localhost:11434/api/chat", json=payload, stream=True)

#     for line in resp.iter_lines():
#         if not line:
#             continue
#         data = json.loads(line.decode())

#         # tool call logging
#         if "tool" in data:
#             yield f"\n🔧 Using tool: {data['tool']}...\n"

#         token = None
#         if "message" in data:
#             token = data["message"].get("content")
#         if token:
#             yield token


# # --------- SIDEBAR UI ----------
# st.sidebar.title("LangGraph Chatbot")

# if st.sidebar.button("➕ New Chat"):
#     st.session_state["thread_id"] = generate_thread()
#     st.session_state["messages"] = []
#     st.rerun()

# st.sidebar.subheader("Conversations")

# labels = [f"Chat {i+1} ({tid[:6]})" for i, tid in enumerate(st.session_state["threads"])]

# active_index = st.session_state["threads"].index(st.session_state["thread_id"])

# selected = st.sidebar.selectbox("Select a chat", labels, index=active_index)

# selected_thread_id = st.session_state["threads"][labels.index(selected)]

# if selected_thread_id != st.session_state["thread_id"]:
#     st.session_state["thread_id"] = selected_thread_id
#     st.session_state["messages"] = load_thread(selected_thread_id)
#     st.rerun()


# # --------- MAIN UI ----------
# st.title("🚀 Streaming Chatbot (with Tool Usage)")

# # Show conversation
# for msg in st.session_state["messages"]:
#     with st.chat_message(msg["role"]):
#         st.write(msg["content"])


# # --------- USER INPUT ----------
# user_input = st.chat_input("Ask something...")

# if user_input:

#     # save user message
#     st.session_state["messages"].append({"role": "user", "content": user_input})

#     with st.chat_message("user"):
#         st.write(user_input)

#     # send into LangGraph memory
#     chatbot.invoke(
#         {"messages": [HumanMessage(content=user_input)]},
#         config={"configurable": {"thread_id": st.session_state["thread_id"]}}
#     )

#     # build full conversation for Ollama streaming
#     messages_for_ollama = st.session_state["messages"]

#     # STREAM RESPONSE
#     with st.chat_message("assistant"):
#         full = [""]

#         def gen():
#             for tok in stream_ollama(messages_for_ollama):
#                 full[0] += tok
#                 yield tok

#         st.write_stream(gen())

#     st.session_state["messages"].append({"role": "assistant", "content": full[0]})

#     # Save assistant reply also to LangGraph memory
#     chatbot.invoke(
#         {"messages": [HumanMessage(content=full[0])]},
#         config={"configurable": {"thread_id": st.session_state["thread_id"]}}
#     )



import streamlit as st
import uuid
import json
import requests
import asyncio

from langchain_core.messages import HumanMessage
from langgraph_tool_backend import chatbot, retrieve_all_threads



# ============================================================
# HELPER FUNCTIONS
# ============================================================

def generate_thread_id():
    return str(uuid.uuid4())


def load_thread(thread_id):
    """Load conversation history from LangGraph (SQLite)."""
    state = chatbot.get_state(
        {"configurable": {"thread_id": thread_id}}
    ).values

    msgs = state.get("messages", [])

    from langchain_core.messages import HumanMessage, AIMessage
    output = []

    for m in msgs:
        if isinstance(m, HumanMessage):
            output.append({"role": "user", "content": m.content})
        else:
            output.append({"role": "assistant", "content": m.content})

    return output



# ============================================================
# 🚀 ASYNC CALLER FOR LANGGRAPH + MCP TOOLS
# ============================================================

def run_chatbot(user_text, thread_id):
    """Runs LangGraph in async mode and returns result."""
    return asyncio.run(
        chatbot.ainvoke(
            {
                "messages": [HumanMessage(content=user_text)]
            },
            config={"configurable": {"thread_id": thread_id}}
        )
    )



# ============================================================
# STREAMLIT SESSION STATE SETUP
# ============================================================

if "threads" not in st.session_state:
    # Load from SQLite
    existing = retrieve_all_threads()
    st.session_state["threads"] = existing

if "thread_id" not in st.session_state:
    if len(st.session_state["threads"]) > 0:
        st.session_state["thread_id"] = st.session_state["threads"][0]
    else:
        st.session_state["thread_id"] = generate_thread_id()

if "messages" not in st.session_state:
    st.session_state["messages"] = load_thread(st.session_state["thread_id"])



# ============================================================
# SIDEBAR UI
# ============================================================

st.sidebar.title("LangGraph + MCP Chatbot")

# New chat
if st.sidebar.button("➕ New Chat"):
    new_id = generate_thread_id()
    st.session_state["thread_id"] = new_id
    st.session_state["messages"] = []
    st.session_state["threads"].append(new_id)
    st.rerun()

# Conversation list
st.sidebar.subheader("Conversations")

labels = [f"Chat {i+1} ({tid[:6]})" for i, tid in enumerate(st.session_state["threads"])]
active_index = st.session_state["threads"].index(st.session_state["thread_id"])

selected = st.sidebar.selectbox("Select a chat", labels, index=active_index)
selected_thread_id = st.session_state["threads"][labels.index(selected)]

if selected_thread_id != st.session_state["thread_id"]:
    st.session_state["thread_id"] = selected_thread_id
    st.session_state["messages"] = load_thread(selected_thread_id)
    st.rerun()

st.sidebar.caption(f"🟢 Active Thread: {st.session_state['thread_id']}")


# ============================================================
# MAIN CHAT UI
# ============================================================

st.title("🚀 Streaming Chatbot (MCP + LangGraph + Tools)")

# Show message history
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])



# ============================================================
# USER INPUT
# ============================================================

user_input = st.chat_input("Ask something...")

if user_input:

    # 1️⃣ Add user message to UI
    st.session_state["messages"].append(
        {"role": "user", "content": user_input}
    )
    with st.chat_message("user"):
        st.write(user_input)

    # 2️⃣ Call LangGraph with MCP tools
    with st.chat_message("assistant"):
        result = run_chatbot(user_input, st.session_state["thread_id"])
        answer = result["messages"][-1].content
        st.write(answer)

    # 3️⃣ Save assistant reply into UI memory
    st.session_state["messages"].append(
        {"role": "assistant", "content": answer}
    )

    # 4️⃣ Save assistant reply into LangGraph memory (SQLite)
    chatbot.invoke(
        {"messages": [HumanMessage(content=answer)]},
        config={"configurable": {"thread_id": st.session_state["thread_id"]}}
    )

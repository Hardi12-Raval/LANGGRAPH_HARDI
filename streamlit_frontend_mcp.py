# streamlit_frontend_mcp.py
import queue
import uuid
import streamlit as st

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langgraph_mcp_backend import chatbot, retrieve_all_threads, submit_async_task,get_thread_title



def generate_thread_id():
    return str(uuid.uuid4())


def load_conversation(thread_id):
    state = chatbot.get_state({"configurable": {"thread_id": thread_id}})
    msgs = state.values.get("messages", [])
    out = []
    for m in msgs:
        role = "user" if isinstance(m, HumanMessage) else "assistant"
        out.append({"role": role, "content": m.content})
    return out


# -------------------------- SESSION INIT -------------------------
if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = retrieve_all_threads()

if "messages" not in st.session_state:
    st.session_state["messages"] = load_conversation(st.session_state["thread_id"])


# -------------------------- SIDEBAR ------------------------------
st.sidebar.title("LangGraph MCP Chatbot")

if st.sidebar.button("➕ New Chat"):
    new_id = generate_thread_id()
    st.session_state["thread_id"] = new_id
    st.session_state["messages"] = []
    st.session_state["chat_threads"].append(new_id)
    st.rerun()

st.sidebar.subheader("Conversations")
for tid in st.session_state["chat_threads"]:
    if st.sidebar.button(str(tid)):
        st.session_state["thread_id"] = tid
        st.session_state["messages"] = load_conversation(tid)
        st.rerun()


# -------------------------- MAIN UI ------------------------------
st.title("🚀 MCP + Tavily Powered Chatbot")

for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

user_input = st.chat_input("Ask anything...")

if user_input:
    st.session_state["messages"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    CONFIG = {
        "configurable": {"thread_id": st.session_state["thread_id"]},
        "metadata": {"thread_id": st.session_state["thread_id"]},
        "run_name": "chat_turn"
    }

    with st.chat_message("assistant"):
        status_box = {"box": None}
        event_queue = queue.Queue()

        async def stream_backend():
            try:
                async for chunk, meta in chatbot.astream(
                    {"messages": [HumanMessage(content=user_input)]},
                    config=CONFIG,
                    stream_mode="messages"
                ):
                    event_queue.put((chunk, meta))
            except Exception as e:
                event_queue.put(("error", e))
            finally:
                event_queue.put(None)

        submit_async_task(stream_backend())

        def stream_ui():
            full = ""
            while True:
                item = event_queue.get()
                if item is None:
                    break

                msg, meta = item

                if msg == "error":
                    raise meta

                if isinstance(msg, ToolMessage):
                    tool_name = getattr(msg, "name", "tool")
                    if status_box["box"] is None:
                        status_box["box"] = st.status(f"🔧 Running `{tool_name}`...", expanded=True)
                    else:
                        status_box["box"].update(label=f"🔧 Running `{tool_name}`...")

                if isinstance(msg, AIMessage):
                    full += msg.content
                    yield msg.content

            return full

        bot_reply = st.write_stream(stream_ui())

        if status_box["box"]:
            status_box["box"].update(label="✅ Tool completed", state="complete", expanded=False)

    st.session_state["messages"].append({"role": "assistant", "content": bot_reply})

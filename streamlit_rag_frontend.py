# ,import uuid
# import streamlit as st

# from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

# from langgraph_rag_backend import (
#     chatbot,
#     ingest_pdf,
#     retrieve_all_threads,
#     thread_document_metadata,
#     get_thread_title,
# )

# # ==========================================================
# # Utilities
# # ==========================================================

# def generate_thread_id():
#     return str(uuid.uuid4())


# def flatten_messages(messages):
#     """
#     Convert LangGraph message history into Streamlit chat format.
#     """
#     flat = []
#     for msg in messages:
#         if isinstance(msg, HumanMessage):
#             flat.append({"role": "user", "content": msg.content})
#         elif isinstance(msg, AIMessage):
#             flat.append({"role": "assistant", "content": msg.content})
#     return flat


# def load_conversation(thread_id: str):
#     """
#     Load full conversation context for a thread.
#     """
#     config = {"configurable": {"thread_id": thread_id}}
#     state = chatbot.get_state(config=config)
#     messages = state.values.get("messages", [])
#     return flatten_messages(messages)


# def reset_chat():
#     tid = generate_thread_id()
#     st.session_state["thread_id"] = tid
#     if tid not in st.session_state["chat_threads"]:
#         st.session_state["chat_threads"].append(tid)
#     st.session_state["message_history"] = []


# # ==========================================================
# # Session State Initialization
# # ==========================================================

# if "thread_id" not in st.session_state:
#     st.session_state["thread_id"] = generate_thread_id()

# if "chat_threads" not in st.session_state:
#     st.session_state["chat_threads"] = retrieve_all_threads()

# if "message_history" not in st.session_state:
#     st.session_state["message_history"] = []

# if "ingested_docs" not in st.session_state:
#     st.session_state["ingested_docs"] = {}

# # Ensure current thread exists
# if st.session_state["thread_id"] not in st.session_state["chat_threads"]:
#     st.session_state["chat_threads"].append(st.session_state["thread_id"])

# current_thread = st.session_state["thread_id"]
# thread_docs = st.session_state["ingested_docs"].setdefault(current_thread, {})
# threads = st.session_state["chat_threads"][::-1]
# selected_thread = None


# # ==========================================================
# # Sidebar UI
# # ==========================================================

# st.sidebar.title("📄 LangGraph PDF Chatbot")
# st.sidebar.markdown(f"**Thread ID:** `{current_thread[:8]}`")

# # New chat
# if st.sidebar.button("➕ New Chat", use_container_width=True):
#     reset_chat()
#     st.rerun()

# # PDF upload
# st.sidebar.subheader("Upload a PDF")
# pdf = st.sidebar.file_uploader("Choose PDF", type=["pdf"])

# if pdf:
#     if pdf.name in thread_docs:
#         st.sidebar.info("PDF already indexed for this chat.")
#     else:
#         with st.sidebar.status("Indexing PDF…", expanded=True):
#             meta = ingest_pdf(
#                 pdf.getvalue(),
#                 thread_id=current_thread,
#                 filename=pdf.name,
#             )
#             thread_docs[pdf.name] = meta
#             st.sidebar.success("PDF indexed successfully.")

# # PDF status
# if thread_docs:
#     last = list(thread_docs.values())[-1]
#     st.sidebar.success(
#         f"📄 {last['filename']}  \n"
#         f"{last['chunks']} chunks • {last['documents']} pages"
#     )
# else:
#     st.sidebar.info("No PDF indexed yet.")

# # Past conversations (titles)
# st.sidebar.subheader("Past conversations")

# for tid in threads:
#     title = get_thread_title(tid)
#     if st.sidebar.button(title, key=f"thread-{tid}"):
#         selected_thread = tid


# # ==========================================================
# # Main Chat UI
# # ==========================================================

# st.title("💬 Multi-Utility RAG Chatbot")

# # Show conversation
# for msg in st.session_state["message_history"]:
#     with st.chat_message(msg["role"]):
#         st.write(msg["content"])

# # User input
# prompt = st.chat_input("Ask a question…")

# if prompt:
#     # Show user message
#     st.session_state["message_history"].append(
#         {"role": "user", "content": prompt}
#     )
#     with st.chat_message("user"):
#         st.write(prompt)

#     config = {"configurable": {"thread_id": current_thread}}

#     # Stream assistant response
#     with st.chat_message("assistant"):
#         status_box = None
#         full_answer = ""

#         for chunk, _ in chatbot.stream(
#             {"messages": [HumanMessage(content=prompt)]},
#             config=config,
#             stream_mode="messages",
#         ):
#             if isinstance(chunk, ToolMessage):
#                 if status_box is None:
#                     status_box = st.status(
#                         f"🔧 Using `{chunk.name}`…", expanded=True
#                     )
#                 else:
#                     status_box.update(
#                         label=f"🔧 Using `{chunk.name}`…",
#                         state="running",
#                     )

#             elif isinstance(chunk, AIMessage):
#                 full_answer += chunk.content
#                 st.write(chunk.content)

#         if status_box:
#             status_box.update(
#                 label="✅ Tool finished",
#                 state="complete",
#                 expanded=False,
#             )

#     # Save assistant reply
#     st.session_state["message_history"].append(
#         {"role": "assistant", "content": full_answer}
#     )

#     # Optional PDF footer
#     meta = thread_document_metadata(current_thread)
#     if meta:
#         st.caption(
#             f"📄 Source: {meta['filename']} "
#             f"({meta['chunks']} chunks)"
#         )


# ==========================================================
# Load Past Thread (Full Context)
# ==========================================================

# if selected_thread:
#     st.session_state["thread_id"] = selected_thread
#     st.session_state["message_history"] = load_conversation(selected_thread)
#     st.session_state["ingested_docs"].setdefault(selected_thread, {})
#     st.rerun()


#-----------------------------------------------------------------------------------------------------------------------------------------------------------------------
#perfect code below


# import uuid
# import streamlit as st
# from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

# from langgraph_rag_backend import (
#     chatbot,
#     ingest_pdf,
#     retrieve_all_threads,
#     thread_document_metadata
#     get_thread_title,
# )

# # ==========================================================
# # Utilities
# # ==========================================================
# def generate_thread_id():
#     return str(uuid.uuid4())

# def flatten_messages(messages):
#     flat = []
#     for item in messages:
#         if isinstance(item, list):
#             for m in item:
#                 if isinstance(m, HumanMessage):
#                     flat.append({"role": "user", "content": m.content})
#                 elif isinstance(m, AIMessage):
#                     flat.append({"role": "assistant", "content": m.content})
#         else:
#             if isinstance(item, HumanMessage):
#                 flat.append({"role": "user", "content": item.content})
#             elif isinstance(item, AIMessage):
#                 flat.append({"role": "assistant", "content": item.content})
#     return flat

# def reset_chat():
#     tid = generate_thread_id()
#     st.session_state["thread_id"] = tid
#     add_thread(tid)
#     st.session_state["message_history"] = []

# def add_thread(tid):
#     if tid not in st.session_state["chat_threads"]:
#         st.session_state["chat_threads"].append(tid)

# def load_conversation(tid):
#     CONFIG = {
#         "configurable": {"thread_id": tid},
#         "metadata": {"thread_id": tid},
#     }
#     state = chatbot.get_state(config=CONFIG)
#     msgs = state.values.get("messages", [])
#     return flatten_messages(msgs)

# # ==========================================================
# # Session State Setup
# # ==========================================================
# if "message_history" not in st.session_state:
#     st.session_state["message_history"] = []

# if "thread_id" not in st.session_state:
#     st.session_state["thread_id"] = generate_thread_id()

# if "chat_threads" not in st.session_state:
#     st.session_state["chat_threads"] = retrieve_all_threads()

# if "ingested_docs" not in st.session_state:
#     st.session_state["ingested_docs"] = {}

# add_thread(st.session_state["thread_id"])

# current_tid = lambda: str(st.session_state["thread_id"])
# thread_docs = st.session_state["ingested_docs"].setdefault(current_tid(), {})
# threads = st.session_state["chat_threads"][::-1]
# selected_thread = None

# # ==========================================================
# # Sidebar UI
# # ==========================================================
# st.sidebar.title("LangGraph PDF Chatbot")
# st.sidebar.markdown(f"**Thread ID:** `{current_tid()}`")

# # New Chat
# if st.sidebar.button("New Chat", use_container_width=True):
#     reset_chat()
#     st.rerun()

# # Upload PDF
# st.sidebar.subheader("Upload a PDF for this chat")
# pdf_file = st.sidebar.file_uploader("Browse files", type=["pdf"])

# if pdf_file:
#     if pdf_file.name in thread_docs:
#         st.sidebar.info(f"'{pdf_file.name}' already indexed.")
#     else:
#         with st.sidebar.status("Indexing PDF…", expanded=True) as box:
#             meta = ingest_pdf(
#                 pdf_file.getvalue(),
#                 thread_id=current_tid(),
#                 filename=pdf_file.name,
#             )
#             thread_docs[pdf_file.name] = meta
#             box.update(label="✅ PDF indexed", state="complete")

# # PDF Status
# if thread_docs:
#     latest = list(thread_docs.values())[-1]
#     st.sidebar.success(
#         f"📄 `{latest.get('filename')}` "
#         f"({latest.get('chunks')} chunks / {latest.get('documents')} pages)"
#     )
# else:
#     st.sidebar.info("No PDF indexed yet.")

# # Past Conversations (titles)
# st.sidebar.subheader("Past conversations")
# if not threads:
#     st.sidebar.write("No past conversations yet.")
# else:
#     for tid in threads:
#         title = get_thread_title(tid)
#         if st.sidebar.button(title, key=f"thread-{tid}"):
#             selected_thread = tid

# # ==========================================================
# # Main Chat UI
# # ==========================================================
# st.title("Multi Utility Chatbot")

# # Render chat history
# for msg in st.session_state["message_history"]:
#     with st.chat_message(msg["role"]):
#         st.write(msg["content"])

# # User Input
# user_prompt = st.chat_input("Ask about your document or use tools")

# if user_prompt:
#     # Display user msg
#     st.session_state["message_history"].append(
#         {"role": "user", "content": user_prompt}
#     )
#     with st.chat_message("user"):
#         st.write(user_prompt)

#     # Backend config
#     CONFIG = {
#         "configurable": {"thread_id": current_tid()},
#         "metadata": {"thread_id": current_tid()},
#     }

#     # Stream assistant output
#     with st.chat_message("assistant"):
#         def stream_sync():
#             assistant_text = ""
#             for chunk, meta in chatbot.stream(
#                 {"messages": [HumanMessage(content=user_prompt)]},
#                 config=CONFIG,
#                 stream_mode="messages",
#             ):
#                 if isinstance(chunk, ToolMessage):
#                     st.status(f"🔧 Using `{chunk.name}`…")

#                 if isinstance(chunk, AIMessage):
#                     assistant_text += chunk.content
#                     yield chunk.content

#             return assistant_text

#         ai_text = st.write_stream(stream_sync())

#     # Save assistant msg
#     st.session_state["message_history"].append(
#         {"role": "assistant", "content": ai_text}
#     )

# # ==========================================================
# # Load Past Thread
# # ==========================================================
# if selected_thread:
#     st.session_state["thread_id"] = selected_thread
#     st.session_state["message_history"] = load_conversation(selected_thread)
#     st.session_state["ingested_docs"].setdefault(str(selected_thread), {})
#     st.rerun()




#--------------------------------------------------------------------------------------------------------------------------------------------------------------------
import uuid
import streamlit as st

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
import time

from langgraph_rag_backend import (
    chatbot,
    ingest_pdf,
    retrieve_all_threads,
    thread_document_metadata,
    get_thread_title,
)

# ==========================================================
# UTILITIES
# ==========================================================
def generate_thread_id():
    return str(uuid.uuid4())

def flatten_messages(messages):
    flat = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            flat.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            flat.append({"role": "assistant", "content": msg.content})
    return flat

def load_conversation(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    state = chatbot.get_state(config=config)
    return flatten_messages(state.values.get("messages", []))

def reset_chat():
    tid = generate_thread_id()
    st.session_state["thread_id"] = tid
    st.session_state["chat_threads"].append(tid)
    st.session_state["message_history"] = []

# ==========================================================
# SESSION STATE
# ==========================================================
if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = retrieve_all_threads()

if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

if "ingested_docs" not in st.session_state:
    st.session_state["ingested_docs"] = {}

if st.session_state["thread_id"] not in st.session_state["chat_threads"]:
    st.session_state["chat_threads"].append(st.session_state["thread_id"])

current_thread = st.session_state["thread_id"]
thread_docs = st.session_state["ingested_docs"].setdefault(current_thread, {})
threads = st.session_state["chat_threads"][::-1]
selected_thread = None

# ==========================================================
# SIDEBAR
# ==========================================================
st.sidebar.title("📄 LangGraph PDF Chatbot")
st.sidebar.markdown(f"**Thread ID:** `{current_thread[:8]}`")

if st.sidebar.button("➕ New Chat", use_container_width=True):
    reset_chat()
    st.rerun()

pdf = st.sidebar.file_uploader("Upload PDF", type=["pdf"])
if pdf and pdf.name not in thread_docs:
    with st.sidebar.status("Indexing PDF…", expanded=True):
        meta = ingest_pdf(pdf.getvalue(), current_thread, pdf.name)
        thread_docs[pdf.name] = meta
        st.sidebar.success("PDF indexed")

if thread_docs:
    last = list(thread_docs.values())[-1]
    st.sidebar.success(
        f"📄 {last['filename']}  \n"
        f"{last['chunks']} chunks • {last['documents']} pages"
    )

st.sidebar.subheader("Past conversations")
for tid in threads:
    if st.sidebar.button(get_thread_title(tid), key=tid):
        selected_thread = tid

# ==========================================================
# MAIN CHAT
# ==========================================================
st.title("💬 Multi-Utility RAG Chatbot")

for msg in st.session_state["message_history"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

prompt = st.chat_input("Ask a question…")

if prompt:
    st.session_state["message_history"].append(
        {"role": "user", "content": prompt}
    )
    with st.chat_message("user"):
        st.write(prompt)

    config = {"configurable": {"thread_id": current_thread}}
    full_answer = ""

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_answer = ""

        for chunk, _ in chatbot.stream(
            {"messages": [HumanMessage(content=prompt)]},
            config=config,
            stream_mode="messages",
        ):
            if isinstance(chunk, AIMessage) and chunk.content:
                full_answer += chunk.content
                placeholder.markdown(full_answer)
                time.sleep(0.02)


    st.session_state["message_history"].append(
        {"role": "assistant", "content": full_answer}
    )

# ==========================================================
# LOAD PAST THREAD
# ==========================================================
if selected_thread:
    st.session_state["thread_id"] = selected_thread
    st.session_state["message_history"] = load_conversation(selected_thread)
    st.session_state["ingested_docs"].setdefault(selected_thread, {})
    st.rerun()
